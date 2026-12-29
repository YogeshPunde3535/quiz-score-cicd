# Quiz Score API with CI/CD

Open the folder containing main.py as your Git repository root. In PowerShell use Python 3.12. Skip the first line if you already have a .venv.

    py -3.12 -m venv .venv
    .\\.venv\\Scripts\\python.exe -m pip install -r requirements-dev.txt
    .\\.venv\\Scripts\\python.exe -m pytest -v

Expect 10 passing API tests. No running server is required for pytest. For check.py, first run the API on port 8080 as described below.

## GitHub Actions

Commit the project including .github/workflows/ci-cd.yml at repository root. Push to main or open a pull request targeting main. Open Actions > Quiz API CI-CD. Pull requests run tests only. Successful main runs also build and test a Docker image, deploy it into a temporary Kind cluster, check the API, upload a three-day artifact and remove the cluster. This leaves no permanent public endpoint.

## Optional local deployment of the Actions artifact

Download and extract the successful run's artifact. From its extracted folder with Docker Desktop running in Linux mode, run the following commands. Check the context says minikube before applying.

    minikube start --driver=docker
    kubectl config current-context
    docker load -i quiz-score.tar
    minikube image load quiz-score.tar
    kubectl apply -f deployed.yaml
    kubectl rollout status deployment/quiz-score
    kubectl port-forward service/quiz-score 8080:80

Visit http://127.0.0.1:8080/ and compare version with the Git commit. Stop forwarding with Ctrl+C. Clean up with kubectl delete -f deployed.yaml when done.

The following manual lab is an alternative for learning individual Docker and Minikube commands.

# Quiz Score | Windows PowerShell lab

Use Docker Desktop running Linux containers, Minikube and kubectl. Install missing tools with winget, then reopen PowerShell and start Docker Desktop. No Python installation needed except for optional checks.

    winget install Docker.DockerDesktop
    winget install Kubernetes.minikube
    winget install Kubernetes.kubectl

Open PowerShell in the extracted directory containing Dockerfile.

## 1. One container

    docker version
    docker build -t quiz-score:v1 .
    docker run -d --rm --name quiz-demo -p 127.0.0.1:8080:8000 quiz-score:v1
    docker logs quiz-demo

Open http://127.0.0.1:8080/docs and try GET /score with 8 and 10. Expect 80. Try 11 and 10. Expect HTTP 400. Optionally run python check.py while the server is running.

    docker stop quiz-demo

The image stays available. The container is removed because of --rm.

## 2. Two Pods

    minikube start --driver=docker
    kubectl config current-context
    kubectl get nodes

Proceed on the minikube context only, with a Ready node.

    minikube image load quiz-score:v1
    kubectl apply -f lab.yaml
    kubectl rollout status deployment/quiz-score
    kubectl get deployment,rs,pods,svc
    kubectl port-forward service/quiz-score 8080:80

Leave this running. Visit the same URL. Compare the server field with the Pod names. Press Ctrl+C to end forwarding before changing Pods. Restart forwarding whenever you want to test again.

## 3. Scale and recover

    kubectl scale deployment/quiz-score --replicas=3
    kubectl rollout status deployment/quiz-score
    kubectl get pods -l app=quiz-score
    $pod = kubectl get pods -l app=quiz-score -o jsonpath='{.items[0].metadata.name}'
    kubectl delete pod $pod
    kubectl get pods -l app=quiz-score -w

Look for a new name and three Ready Pods. Ctrl+C stops watching. Reapplying lab.yaml later restores its two replicas and v1 image.

## 4. Observe traffic from inside the cluster

    kubectl exec deployment/quiz-score -- python -c "import urllib.request as u,json; print([json.load(u.urlopen('http://quiz-score/'))['server'] for i in range(12)])"

Each call opens a connection to the Service DNS name. Multiple Pod names may appear. Equal distribution is not guaranteed. A single port-forward session selects just one Pod.

## 5. Release and rollback

    docker build --build-arg VERSION=v2 -t quiz-score:v2 .
    minikube image load quiz-score:v2
    kubectl set image deployment/quiz-score api=quiz-score:v2
    kubectl rollout status deployment/quiz-score
    kubectl rollout history deployment/quiz-score
    kubectl port-forward service/quiz-score 8080:80

Check http://127.0.0.1:8080/ for v2. Press Ctrl+C.

    kubectl rollout undo deployment/quiz-score
    kubectl rollout status deployment/quiz-score

Repeat port forwarding and verify v1. Only the displayed version changes in this exercise.

## 6. Troubleshooting and cleanup

    kubectl describe pods -l app=quiz-score
    kubectl logs -l app=quiz-score --tail=20
    kubectl get events --sort-by=.metadata.creationTimestamp

ErrImageNeverPull means the exact image is missing on the node. Load the matching tag and retry. For port conflicts use 8081 instead of 8080 on the left and in the browser. check.py expects 8080.

    kubectl delete -f lab.yaml
    minikube stop

Stopping pauses the whole local Minikube cluster. Skip this if other labs need it.
