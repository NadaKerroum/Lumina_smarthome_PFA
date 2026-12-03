FROM php:8.3-fpm-alpine AS base

# 1. Dépendances système + extensions PHP nécessaires
RUN apk add --no-cache \
        icu-dev \
        libzip-dev \
        libpng-dev \
        libjpeg-turbo-dev \
        freetype-dev \
        zip \
        unzip \
        git \
        bash \
        mariadb-client \
        $PHPIZE_DEPS \
    && docker-php-ext-configure gd --with-freetype --with-jpeg \
    && docker-php-ext-install \
        intl \
        pdo \
        pdo_mysql \
        opcache \
        zip \
        gd \
    && apk del $PHPIZE_DEPS

# 2. Installation de Composer
COPY --from=composer:2 /usr/bin/composer /usr/bin/composer

WORKDIR /var/www/html

# 3. Configuration PHP personnalisée
COPY docker/php.ini /usr/local/etc/php/conf.d/app.ini

# 4. Copie du code source dans le conteneur
COPY . .

# 5. Définition de l'environnement de production + installation des dépendances Composer
ENV APP_ENV=prod
RUN composer install \
        --no-dev \
        --no-interaction \
        --no-progress \
        --optimize-autoloader \
    && composer clear-cache

# 6. Création des dossiers requis + attribution des bonnes permissions
RUN mkdir -p var/cache var/log public/uploads config/jwt \
    && chown -R www-data:www-data var public/uploads config/jwt \
    && chmod -R 775 var public/uploads config/jwt

# 7. Configuration de l'entrypoint
COPY docker/entrypoint.sh /usr/local/bin/entrypoint.sh
RUN chmod +x /usr/local/bin/entrypoint.sh

EXPOSE 9000

ENTRYPOINT ["entrypoint.sh"]
CMD ["php-fpm"]