# Checklist de Seguridad — TaskFlow

1. **Secretos:** `.env` ignorado en `.gitignore`; `.env.example` en Git; `SECRET_KEY`, `DEBUG` y `ALLOWED_HOSTS` cargados desde entorno en `config/settings.py`.
2. **Acceso Web:** `crear`, `cambiar_estado` y `eliminar` protegidos con `@login_required`; cierre de sesión mediante `POST` en `LogoutView`.
3. **Acceso API:** `TareaViewSet`, `GrupoViewSet` y `TrimestreViewSet` protegidos con `IsAuthenticatedOrReadOnly`.
4. **CSRF:** `{% csrf_token %}` en formularios HTML y cabecera `X-CSRFToken` en `app_frontend.js` y `relaciones_frontend.js`.
5. **Ejecución de Test:** `python manage.py test` ejecutado sin novedades.