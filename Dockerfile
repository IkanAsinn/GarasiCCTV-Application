FROM nginx:stable-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY index.html robots.txt sitemap.xml /usr/share/nginx/html/
COPY css /usr/share/nginx/html/css
COPY js /usr/share/nginx/html/js
COPY assets /usr/share/nginx/html/assets
# Cloudflare caches CSS and JS for hours, so give each version its own address
RUN cd /usr/share/nginx/html && for f in css/site.css js/site.js js/scene.js; do sed -i "s|\"$f\"|\"$f?v=$(md5sum $f | cut -c1-8)\"|" index.html && grep -q "$f?v=" index.html || exit 1; done
