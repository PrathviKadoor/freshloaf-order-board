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

Follow the Day 9 lab sheet. This starter is a first version and is not finished or secure.

## Web Container Health Check

### Objective
Implemented a health check to monitor the availability of the Nginx web service running inside the container.

### Implementation
Added the following instruction to `web/Dockerfile`:

```dockerfile
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:8080/ || exit 1
```

### Health Check Configuration

| Parameter | Value |
|---|---|
| Interval | 30 seconds |
| Timeout | 5 seconds |
| Start Period | 10 seconds |
| Retries | 3 |
| Endpoint | http://localhost:8080/ |

### Build the Web Image

```bash
podman build --format docker -t freshloaf-web:healthcheck ./web
```

Docker image format is used because the HEALTHCHECK instruction is not supported in Podman's default OCI image format.

### Run the Web Container

Ensure the API container is running on the freshloaf-net network and the old Web container is removed.

```bash
podman run -d --name web --network freshloaf-net -p 8080:8080 freshloaf-web:healthcheck
```

### Verify Container Health

```bash
podman healthcheck run web
podman ps
```

### Test Result

- Web image built successfully.
- Health check configuration verified.
- Web container started successfully.
- Container health status: Healthy.
- Test status: PASS.

### Benefits

- Automatic monitoring of Web service availability.
- Detection of unhealthy Web containers.
- Improved container observability and troubleshooting.

Note: This health check monitors the Nginx Web service, not the backend API.