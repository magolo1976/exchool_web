# Validación previa a la publicación: web de Exchool

- Desde la raíz, ejecutar `python _qa/validate.py`. Servir la copia por HTTP local para probarla en un navegador; abrir `index.html` como archivo no equivale al entorno de publicación.
- Probar desde 320 px: foco en el primer enlace al abrir el menú, Tab a la segunda opción, Escape devuelve el foco al botón, seleccionar una sección desplaza y enfoca su título. La cabecera debe seguir visible al bajar.
- Probar el atajo de teclado al contenido, el menú y las cinco FAQ, con y sin JavaScript. Los CTAs deben conservar su dirección en la PWA; no se modifica la aplicación.
- Confirmar que no se descarga el antiguo PNG grande, que las variantes de imagen funcionan y que Montserrat se sirve desde la propia web con su licencia incluida.
- Verificar página canónica, robots.txt, sitemap.xml, vista previa social y ausencia de errores en consola. Comprobar la política de contenido con la página real, no solo en una copia local.

## Antes del lanzamiento público

1. Privacidad y Términos ya son públicos y están enlazados desde el pie de todas las páginas. Revisar una vez al año o cuando cambie el tratamiento de datos; actualizar la fecha de «última actualización». No añadir datos fiscales que no se hayan decidido publicar.
2. Confirmar que el sitio canónico con www devuelve 200 y que las otras variantes redirigen allí de forma estable desde dos redes. No tocar el subdominio de la app. CNAME no se cambia.
3. Revisar cabeceras a nivel de hosting. La política en HTML restringe recursos y formularios, pero **no sustituye** una cabecera para restricciones de enmarcado, HSTS u otras políticas del host.
4. Tras cada publicación, comprobar los recursos y la revisión servida, repetir navegación/accesibilidad/SEO en la URL pública y verificar aún en Android Chrome y iOS Safari reales. No iniciar pruebas funcionales de la app hasta una autorización separada.
