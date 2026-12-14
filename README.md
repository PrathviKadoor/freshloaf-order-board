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