#!/bin/bash
set -e

echo " Waiting for database connection..."
until php -r "
try {
    \$pass = getenv('DB_PASSWORD') ?: 'nada12345**';
    \$host = getenv('DB_HOST') ?: 'database';
    new PDO(\"mysql:host=\$host;port=3306\", 'root', \$pass);
    exit(0);
} catch (Exception \$e) {
    exit(1);
}
" 2>/dev/null; do
  sleep 2
  echo "Still waiting for database..."
done
echo "Database is up and reachable!"

# 1. Génération des clés JWT si absentes dans le volume
if [ ! -f config/jwt/private.pem ]; then
  echo " Generating JWT keys..."
  php bin/console lexik:jwt:generate-keypair --skip-if-exists
fi

# 2. Application des migrations
echo " Running database migrations..."
php bin/console doctrine:migrations:migrate --no-interaction --allow-no-migration || true

# 3. Réinitialisation et préchauffage du cache Symfony (CRUCIAL en mode Prod)
echo " Clearing and warming up Symfony cache..."
php bin/console cache:clear --no-warmup
php bin/console cache:warmup

# 4. Attribution stricte des permissions pour le serveur Web (www-data)
echo "Setting correct permissions on var, uploads, and jwt..."
chown -R www-data:www-data var public/uploads config/jwt
chmod -R 775 var public/uploads config/jwt

echo " Starting PHP-FPM..."
exec "$@"