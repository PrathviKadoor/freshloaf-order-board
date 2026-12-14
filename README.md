# FreshLoaf order board (starter)

Two small services:

- `api/`  returns today's orders as JSON (Python, Flask, port 5000).
- `web/`  shows them on a page (nginx, port 80) and passes `/api/...` to the API.

## Run it

```bash
docker network create freshloaf
docker build -t freshloaf-api ./api
docker build -t freshloaf-web ./web
docker run -d --name api --network freshloaf freshloaf-api
docker run -d --name web --network freshloaf -p 8080:80 freshloaf-web
```

Open http://localhost:8080 . You should see three orders.
If you run this on a cloud VM, open the web port in the security group and use the VM's address instead of localhost.

## Your tasks


## Changes Implemented
- Added HEALTHCHECK instruction to the Web Dockerfile.
- Configured health check interval, timeout, start period and retries.
- Preserved existing non-root container security configuration.

## Testing Performed
- Successfully built the Web image using Podman with Docker image format.
- Executed a manual health check.
- Verified Web container status as healthy.

## Result
Web container health check successfully implemented and verified.

## Scope
Monitors Nginx Web service availability.