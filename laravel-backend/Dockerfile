# ─── Build stage ─────────────────────────────────────────────────────────────
FROM php:8.3-cli AS base

WORKDIR /var/www/html

# System dependencies
RUN apt-get update && apt-get install -y \
    git \
    curl \
    zip \
    unzip \
    libzip-dev \
    libpng-dev \
    libonig-dev \
    libxml2-dev \
    && docker-php-ext-install \
        pdo_mysql \
        mbstring \
        zip \
        exif \
        pcntl \
        bcmath \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Composer
COPY --from=composer:2 /usr/bin/composer /usr/bin/composer

# Copy project files
COPY . .

# Install PHP dependencies
RUN composer install --no-dev --optimize-autoloader --no-interaction

# Generate app key if not set (safe for fresh containers)
RUN php artisan key:generate --no-interaction --force || true

# Cache config for performance
RUN php artisan config:cache || true

EXPOSE 8000

# ─── Start Laravel dev server ─────────────────────────────────────────────────
CMD ["php", "artisan", "serve", "--host=0.0.0.0", "--port=8000"]
