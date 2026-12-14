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

## Bug Fix: 502 Bad Gateway After API Container Recreation

### Bug Description

While implementing the backend API health check, the API container was recreated using the updated image. After recreation, the Web application returned a 502 Bad Gateway error even though the backend API was running correctly.

### Steps to Reproduce

1. Start both Web and API containers.
2. Verify that the API returns 200 OK.
3. Remove and recreate the API container.
4. Access the /api/orders endpoint without restarting the Web container.
5. Observe the 502 Bad Gateway error.

### Root Cause Analysis

The following commands were used to investigate the issue:

```bash
podman logs --tail 20 web

podman exec web curl -i http://api:5000/orders

podman inspect --format '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' api

podman exec web cat /etc/resolv.conf
```

| Parameter | Observed Result |
|---|---|
| Old API IP address | 10.89.0.6 |
| New API IP address | 10.89.0.8 |
| Podman DNS server | 10.89.0.1 |
| Direct API response | 200 OK |
| Response through Nginx | 502 Bad Gateway |
| Nginx error | Host is unreachable |

Nginx retained the old API IP address instead of resolving the updated IP address after container recreation.

### Solution Implemented

Modified `web/nginx.conf` to enable dynamic DNS resolution.

```nginx
upstream api_backend {
    zone api_backend 64k;
    resolver 10.89.0.1 valid=5s ipv6=off;
    server api:5000 resolve;
}
```

Updated the proxy configuration:

```nginx
location /api/ {
    proxy_pass http://api_backend/;
}
```

This allows Nginx to dynamically resolve the API container IP address using the Podman DNS server.

### Build and Configuration Validation

```bash
podman build --format docker -t freshloaf-web:bugfix ./web

podman run --rm --network freshloaf-net freshloaf-web:bugfix nginx -t
```

Nginx configuration validation was successful.

### Testing and Verification

The API container was recreated again, and connectivity was verified using:

```bash
podman healthcheck run api

curl.exe -i http://localhost:8080/api/orders
```

### Before and After Results

| Parameter | Before Fix | After Fix |
|---|---|---|
| API connectivity | Persistent 502 Bad Gateway | Recovered to 200 OK |
| DNS resolution | Static | Dynamic |
| Manual Web restart | Required | Not required |
| API reconnection | Failed | Successful |

### Conclusion

The API reconnection issue was resolved by implementing dynamic DNS resolution in Nginx. A temporary 502 response was observed during recovery, followed by a successful 200 OK response without manually restarting the Web container.

The configured DNS server address is specific to the current Podman network.

**Test Status: PASS**
Follow the Day 9 lab sheet. This starter is a first version and is not finished or secure.

## Web Container Health Check

### Objective
Implemented a health check to monitor the availability of the Nginx web service running inside the container.

### Implementation
Added the following instruction to `web/Dockerfile`:

```dockerfile
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:8080/ || exit 1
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
