# StealthSurf source (неофициальный)
1. Создайте публичный репозиторий stealthsurf-repo, загрузите все файлы, включая .github/workflows/update.yml.
2. Settings → Pages → Build and deployment → Source → GitHub Actions.
3. Actions → Update StealthSurf source → Run workflow (default branch).
4. После успешного запуска добавьте https://USERNAME.github.io/stealthsurf-repo/source.json в Feather.
Проверка дважды в час. IPA не публикуется на GitHub, скачивается с CDN. Если CDN недоступен, запуск завершится ошибкой, предыдущая публикация сохранится. При одинаковой версии/разных сборках Feather может не показать обновление автоматически. Иконка заменяется нейтральной, если извлечь обычный PNG не удалось. Уведомления Telegram не настроены. GitHub может задерживать расписание и отключать его при длительной неактивности.
