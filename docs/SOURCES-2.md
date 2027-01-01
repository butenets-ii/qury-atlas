# Qury Atlas 0.2.0 · Архитектурные ориентиры и протоколы

[К сведениям о сторонних компонентах](THIRD_PARTY_NOTICES.md)

Выбранные версии рассмотрены по первичным источникам. В Atlas не переносили код, схемы, фирменные материалы или исполняемые модули этих проектов. Системы не устанавливались. Совместимость с реальными провайдерами не проверялась.

## Vibe Kanban

[v0.1.48](https://github.com/BloopAI/vibe-kanban/releases/tag/v0.1.48.1796459290) · `4b45975` · [Apache-2.0](https://github.com/BloopAI/vibe-kanban/blob/v0.1.48.1796459290/LICENSE)

Карточка связана с отдельной веткой и просмотром изменений. Для будущего исполнителя Atlas можно выделять Git worktree на запуск. Права на файлы и сеть нужно ограничивать отдельно. В релизе исправлены проблемы доступа к локальному API через предпросмотр. В MVP встроенный прокси не нужен. [Рабочие пространства](https://github.com/BloopAI/vibe-kanban/blob/v0.1.48.1796459290/README.md) и [модули сервера](https://github.com/BloopAI/vibe-kanban/blob/v0.1.48.1796459290/Cargo.toml).

## OpenAgents

[launcher-v1.1.23](https://github.com/openagents-org/openagents/releases/tag/launcher-v1.1.23) · `804a3dd`

В корне [Apache-2.0](https://github.com/openagents-org/openagents/blob/launcher-v1.1.23/LICENSE), в манифестах [launcher 1.1.23](https://github.com/openagents-org/openagents/blob/launcher-v1.1.23/packages/launcher/package.json) и [agent-connector 0.2.282](https://github.com/openagents-org/openagents/blob/launcher-v1.1.23/packages/agent-connector/package.json) указана MIT. Версия тега относится к приложению запуска. Полезна общая переписка людей и агентов. Назначение исполнителя, согласование и запуск — отдельные действия. [Устройство Workspace и работа с задачами](https://github.com/openagents-org/openagents/blob/launcher-v1.1.23/workspace/README.md).

## Open WebUI

[v0.14.3](https://github.com/open-webui/open-webui/releases/tag/v0.14.3) · `dd63cdd`

Ориентир для навигации по чатам и [хранения истории на сервере](https://github.com/open-webui/open-webui/blob/v0.14.3/backend/open_webui/models/chats.py). [Open WebUI License, п. 4](https://github.com/open-webui/open-webui/blob/v0.14.3/LICENSE) ограничивает изменение бренда. Исключения охватывают до 50 пользователей за любые последовательные 30 дней, предварительное письменное разрешение или соответствующую корпоративную лицензию. Для ранних материалов действуют [прежние условия](https://github.com/open-webui/open-webui/blob/v0.14.3/LICENSE_HISTORY). В Atlas сохраняем собственное оформление.

## Agent Client Protocol (ACP)

[schema-v1.39.1](https://github.com/agentclientprotocol/agent-client-protocol/releases/tag/schema-v1.39.1) · `5ae7a2a` · [Apache-2.0](https://github.com/agentclientprotocol/agent-client-protocol/blob/schema-v1.39.1/LICENSE)

Стабильная версия протокола в этом выпуске — **1**. Клиент и агент согласуют её и доступные операции при `initialize`. Вызов `session/load` возможен лишь при поддержке `loadSession`. При смене агента будущему адаптеру Atlas потребуется создать новую сессию и передать сохранённую сводку. Перенос внутреннего состояния провайдера не гарантирован. [Версии схемы и протокола](https://github.com/agentclientprotocol/agent-client-protocol/blob/schema-v1.39.1/README.md), [восстановление сессий](https://agentclientprotocol.com/protocol/v1/session-setup).

## Model Context Protocol (MCP)

[2026-07-28](https://github.com/modelcontextprotocol/modelcontextprotocol/releases/tag/2026-07-28) · `5f5440b`

В будущем разрешать `resources/list` и `resources/read` только для утверждённых снимков конкретного проекта с проверкой прав при каждом обращении. Доступ к произвольным файлам сервера исключить. [Спецификация ресурсов](https://modelcontextprotocol.io/specification/2026-07-28/server/resources).

[LICENSE выпуска](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/2026-07-28/LICENSE) описывает переход на Apache-2.0 для кода и спецификации, сохранение MIT для части ранних вкладов и CC BY 4.0 для прочей документации. [README](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/2026-07-28/README.md) упрощённо указывает MIT.
