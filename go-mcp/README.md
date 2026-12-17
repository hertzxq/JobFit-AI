# Статистика откликов JobFit AI

Сервер работает через стандартные потоки ввода и вывода. Инструмент `applications_stats` возвращает общее число откликов и количество записей по каждому статусу.

Сначала запустите PostgreSQL и создайте таблицы по [инструкции проекта](../README.md). Для сборки нужен Go.

```bash
cd go-mcp
go mod init applications-mcp
go get github.com/modelcontextprotocol/go-sdk@latest github.com/jackc/pgx/v5@latest
go build -o applications-mcp .
claude mcp add applications-stats -- "$PWD/applications-mcp"
```

Инициализация модуля нужна только при первой сборке. По умолчанию сервер подключается к локальной базе на порту 5434. Для другой базы передайте переменную окружения `DATABASE_URL` процессу сервера.
