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
## Backend API Health Check

### Objective
Monitor the availability of the Flask backend API and verify that the container is functioning correctly.

### Implementation

Added the HEALTHCHECK instruction to `api/Dockerfile`.

```dockerfile
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:5000/orders', timeout=3)" || exit 1
```

### Health Check Configuration

| Parameter | Value |
|---|---|
| Interval | 30 seconds |
| Timeout | 5 seconds |
| Start Period | 10 seconds |
| Retries | 3 |
| Endpoint | http://localhost:5000/orders |

### Build and Run

```bash
podman build --format docker -t freshloaf-api:healthcheck ./api

podman run -d --name api --network freshloaf-net freshloaf-api:healthcheck
```

### Health Check Verification

```bash
podman healthcheck run api
podman ps
```

### API Connectivity Verification

```bash
curl.exe -i http://localhost:8080/api/orders
```

### Results

- API image built successfully.
- Backend API container status verified as healthy.
- All three orders returned successfully.
- Existing non-root security configuration preserved.
- API port not published externally.

Status: PASS

---

## Container Resource Monitoring

### Objective
Monitor CPU utilization, memory usage and network activity of both Web and API containers.

### Monitoring Commands

```bash
podman stats
podman stats --no-stream
```

### Observed Results

| Parameter | Web Container | API Container |
|---|---|---|
| CPU Usage | 0.03% | 0.29% |
| Memory Usage | 11.76 MB | 29.63 MB |
| Reported Memory Limit | 16.48 GB | 16.48 GB |
| Memory Utilization | 0.07% | 0.18% |
| Network I/O | 2.298 kB / 2.001 kB | 4.429 kB / 2.716 kB |
| PIDs | 15 | 1 |

### Observations

- Both containers showed low CPU and memory utilization.
- Total memory consumption was approximately 41.39 MB.
- Resource monitoring was successfully performed.
- Resource usage may vary depending on workload.
- No explicit resource limits were configured.

### Benefits

- Automatic service availability monitoring.
- Detection of unhealthy containers.
- CPU and memory utilization monitoring.
- Improved performance monitoring and troubleshooting.

Status: PASS
