#!/usr/bin/env bash
# Runs ON THE RENTED MACHINE. Downloads AWS Academy's café app from AWS and installs it.
# Safe to run again: it starts with an empty order list.
set -e
src=https://aws-tc-largeobjects.s3.us-west-2.amazonaws.com/CUR-TF-200-ACACAD-3-113230/03-lab-mod5-challenge-EC2/s3
cd "$(mktemp -d)"
echo "1/4 Downloading the café app and the AWS library for PHP ..."
curl -fsSLO $src/cafe.zip
curl -fsSLO $src/db.zip
curl -fsSL https://docs.aws.amazon.com/aws-sdk-php/v3/download/aws.phar -o aws.phar
echo "2/4 Copying the pages into the web server's folder ..."
unzip -q cafe.zip && unzip -q db.zip
sudo rm -rf /var/www/html/cafe
sudo cp -r cafe /var/www/html/cafe
sudo cp aws.phar /var/www/html/cafe/
sudo chmod -R a+rX /var/www/html/cafe
echo "3/4 Creating the database user and the menu ..."
sudo mariadb -e "CREATE OR REPLACE USER 'admin'@'localhost' IDENTIFIED BY 'Lab123#'; GRANT ALL PRIVILEGES ON cafe_db.* TO 'admin'@'localhost';"
sudo mariadb < db/sql/create-db.sql
echo "4/4 Setting the clock and restarting the web server ..."
grep -q '^date.timezone' /etc/php.ini || echo 'date.timezone = "America/New_York"' | sudo tee -a /etc/php.ini >/dev/null
[ "$1" = --no-restart ] || sudo systemctl restart httpd php-fpm
echo "✅ The café app is installed: $(sudo mariadb -N -e 'SELECT COUNT(*) FROM cafe_db.product') products on the menu"
