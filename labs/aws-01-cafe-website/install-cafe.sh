#!/bin/bash
# The to-do list for the rented computer. It runs by itself when the computer starts for the first time.
set -e

# 1. Install a web server, PHP and a database, and start them
dnf install -y httpd php php-mysqlnd mariadb105-server unzip
systemctl enable --now httpd mariadb

# 2. Download the café app from AWS
from=https://aws-tc-largeobjects.s3.us-west-2.amazonaws.com/CUR-TF-200-ACACAD-3-113230/03-lab-mod5-challenge-EC2/s3
cd "$(mktemp -d)"
curl -fsSLO $from/cafe.zip
curl -fsSLO $from/db.zip
curl -fsSLO https://docs.aws.amazon.com/aws-sdk-php/v3/download/aws.phar
unzip -q cafe.zip
unzip -q db.zip

# 3. Create the database with the menu
mariadb -e "CREATE OR REPLACE USER 'admin'@'localhost' IDENTIFIED BY 'Lab123#'"
mariadb -e "GRANT ALL PRIVILEGES ON cafe_db.* TO 'admin'@'localhost'"
mariadb < db/sql/create-db.sql

# 4. Put the pages in the web server's folder
cp aws.phar cafe/
cp -r cafe /var/www/html/
chmod -R a+rX /var/www/html/cafe
echo '<meta http-equiv="refresh" content="0; url=/cafe/">' > /var/www/html/index.html
echo 'date.timezone = "America/New_York"' >> /etc/php.ini
systemctl restart httpd php-fpm
