# Chart curso-kubernetes

El chart contiene Deployment, Service interno, ConfigMap y HPA. Usa el
namespace seleccionado al instalar la release; no crea el namespace ni
una Route de OpenShift.

Los valores de imagen, configuracion, recursos y autoescalado se encuentran
en `values.yaml`. No incluyas informacion sensible en el ConfigMap.
El HPA controla las replicas entre 2 y 5 y requiere metricas de CPU y memoria.

Antes de instalar, revisa las cuotas y las restricciones de seguridad del
proyecto de OpenShift, y evita nombres de release que coincidan con recursos
existentes no administrados por Helm.

Para validar sin desplegar:

```bash
helm lint k8s/curso-kubernetes
helm template curso-helm k8s/curso-kubernetes --namespace grecalde-dev
```
