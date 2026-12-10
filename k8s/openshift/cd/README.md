# Despliegue continuo en OpenShift

El workflow construye la imagen en GitHub Actions y, si la publicacion tiene
exito, un runner privado en Ubuntu actualiza la imagen del Deployment
`curso-kubernetes` en `grecalde-dev` y espera a que termine el rollout.
No aplica automaticamente cambios a los manifiestos, HPA ni Route. Los
deployments de ramas distintas de `main` no se actualizan.

El runner ejecuta codigo de GitHub en la VM. Usalo solamente con un
repositorio y colaboradores de confianza; manten la VM encendida y el
runner conectado. La cuenta de servicio tiene permisos de lectura,
modificacion y observacion del Deployment indicado: esos permisos permiten
modificar el Deployment completo, no solo su imagen.

## Preparar el acceso

Desde Ubuntu, con la sesion de OpenShift del laboratorio activa y desde
la raiz del repositorio:

```bash
export KUBECONFIG="$HOME/.kube/openshift-curso-config"
oc whoami
oc project grecalde-dev
oc apply -f k8s/openshift/cd/access.yaml
```

El Secret creado solicita un token de cuenta de servicio de larga duracion.
Es una credencial sensible: no la muestres, no la compartas ni la subas a
GitHub. Si el laboratorio no permite generar este tipo de token, consulta al
administrador; el despliegue no funcionara sin una credencial valida.

Espera unos segundos para que OpenShift genere el token y ejecuta:

```bash
python3 - <<'PY'
import base64
import json
import os
import subprocess
from pathlib import Path

namespace = "grecalde-dev"
account = "github-actions-cd"
config_path = Path.home() / ".kube" / "openshift-cd-config"
server_path = Path.home() / ".kube" / "openshift-cd-server"
if config_path.exists() or server_path.exists():
    raise SystemExit("Ya existe la configuracion de CD; revisala antes de reemplazarla.")

current = json.loads(subprocess.check_output(
    ["oc", "config", "view", "--raw", "--minify", "--flatten", "-o", "json"]
))
cluster = current["clusters"][0]["cluster"]
if not cluster["server"].startswith("https://") or cluster.get("insecure-skip-tls-verify"):
    raise SystemExit("La conexion a OpenShift debe usar HTTPS con verificacion TLS.")
secret = json.loads(subprocess.check_output(
    ["oc", "get", "secret", account + "-token", "-n", namespace, "-o", "json"]
))
encoded_token = secret.get("data", {}).get("token")
if not encoded_token:
    raise SystemExit("El token todavia no esta disponible; espera y vuelve a intentarlo.")
token = base64.b64decode(encoded_token, validate=True).decode("utf-8")
if not token:
    raise SystemExit("El token esta vacio.")
config = {
    "apiVersion": "v1",
    "kind": "Config",
    "clusters": [{"name": "openshift", "cluster": cluster}],
    "users": [{"name": account, "user": {"token": token}}],
    "contexts": [{
        "name": "openshift-cd",
        "context": {"cluster": "openshift", "user": account, "namespace": namespace},
    }],
    "current-context": "openshift-cd",
}
for path, content in (
    (server_path, cluster["server"] + "\n"),
    (config_path, json.dumps(config)),
):
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as file:
        file.write(content)
print("Configuracion de CD creada sin mostrar el token.")
PY
```

Verifica la identidad y los permisos sin mostrar el token:

```bash
oc --kubeconfig "$HOME/.kube/openshift-cd-config" whoami
oc --kubeconfig "$HOME/.kube/openshift-cd-config" auth can-i patch deployment/curso-kubernetes -n grecalde-dev
oc --kubeconfig "$HOME/.kube/openshift-cd-config" auth can-i list deployment/curso-kubernetes -n grecalde-dev
oc --kubeconfig "$HOME/.kube/openshift-cd-config" auth can-i watch deployment/curso-kubernetes -n grecalde-dev
```

La identidad debe ser `system:serviceaccount:grecalde-dev:github-actions-cd`
y las tres respuestas deben ser `yes`.

## Preparar el runner

En GitHub, abre el repositorio y entra en **Settings > Actions > Runners >
New self-hosted runner**. Sigue las instrucciones de Linux en la misma VM
de Ubuntu, con el mismo usuario que creo la configuracion anterior. Durante
la configuracion agrega la etiqueta `openshift-cd`. No compartas el token
temporal de registro que aparece en GitHub.

Deja el runner ejecutandose y comprueba que aparezca **Idle** en GitHub.
Necesita `oc`, acceso HTTPS al API de OpenShift y los archivos de
configuracion anteriores. Si el runner se ejecuta como servicio, debe usar
ese mismo usuario y directorio HOME.

Cada push a `main` inicia la construccion; tras publicar la imagen, el job
de despliegue usa ese runner. Revisa ambos jobs en la pestaña **Actions** y
comprueba el resultado en OpenShift:

```bash
oc get deployment,pods,hpa -n grecalde-dev
oc rollout status deployment/curso-kubernetes -n grecalde-dev
```

Para revocar el acceso, deten el runner y elimina el Secret
`github-actions-cd-token` y el RoleBinding `github-actions-cd` en
`grecalde-dev`. Elimina tambien la configuracion privada de CD de la VM
cuando ya no la necesites.
