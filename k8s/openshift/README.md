# Manifiestos para OpenShift

Estos manifiestos usan el proyecto existente `grecalde-dev` y no modifican
los recursos de MicroK8s. `namespace.yaml` documenta el proyecto; no es
necesario aplicarlo en un laboratorio donde ya existe y donde el usuario
puede no tener permisos para administrar namespaces.

El Deployment usa la misma imagen, configuracion y recursos que el chart.
El HPA controla entre 2 y 5 replicas y requiere metricas del cluster.
El Service es interno; estos archivos no crean una Route.

Para reemplazar la release `curso-helm` por estos manifiestos, primero
verifica la sesion, el proyecto, los permisos, las cuotas y que los nombres
`curso-kubernetes`, `curso-kubernetes-config`, `curso-kubernetes-service` y
`curso-kubernetes-hpa` no pertenezcan a otros recursos existentes. La
desinstalacion de Helm interrumpe la aplicacion hasta que el nuevo Deployment
este listo. Si el nombre de la release es diferente, no ejecutes la
desinstalacion hasta verificarlo. Conserva el kubeconfig de OpenShift
separado del de MicroK8s.

Desde la raiz del repositorio en Ubuntu:

```bash
export KUBECONFIG="$HOME/.kube/openshift-curso-config"
oc whoami
oc project grecalde-dev
oc get deployment,service,configmap,hpa -n grecalde-dev
oc describe quota -n grecalde-dev
sudo microk8s helm3 --kubeconfig "$KUBECONFIG" --namespace grecalde-dev list
```

Tras comprobar que el proyecto y la release son correctos, valida los
manifiestos antes de desinstalar. Si la validacion falla, no continues:

```bash
oc apply --dry-run=server -f k8s/openshift/yamls
```

Reemplaza la release y aplica los manifiestos:

```bash
sudo microk8s helm3 --kubeconfig "$KUBECONFIG" --namespace grecalde-dev uninstall curso-helm --wait &&
  oc apply -f k8s/openshift/yamls
oc rollout status deployment/curso-kubernetes -n grecalde-dev
oc get deployment,pods,service,configmap,hpa -n grecalde-dev
oc describe hpa curso-kubernetes-hpa -n grecalde-dev
```

Para comprobar la respuesta desde Ubuntu, ejecuta en una terminal:

```bash
oc port-forward -n grecalde-dev service/curso-kubernetes-service 8000:8000
```

En otra terminal, ejecuta `curl http://localhost:8000/health/live`; debe
responder `hola mundo`. Deten el port-forward con Ctrl+C al terminar.
