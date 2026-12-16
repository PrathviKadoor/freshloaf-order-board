FROM nginxinc/nginx-unprivileged:1.27-alpine
COPY nginx.conf.template /etc/nginx/templates/default.conf.template

ENV NGINX_ENVSUBST_FILTER=^DNS_RESOLVER$

COPY nginx.conf.template /etc/nginx/templates/default.conf.template

COPY --chmod=755 19-dns-resolver.envsh /docker-entrypoint.d/19-dns-resolver.envsh
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:8080/ || exit 1