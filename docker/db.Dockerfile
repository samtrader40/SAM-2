FROM postgres:16
COPY ops/database_roles.sql /docker-entrypoint-initdb.d/0000-database-roles.sql
COPY docker/create-runtime-role.sh /docker-entrypoint-initdb.d/9999-create-runtime-role.sh
RUN chmod 0755 /docker-entrypoint-initdb.d/9999-create-runtime-role.sh
