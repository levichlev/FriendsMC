# FriendsMC 26.3

Клиент для дружеского сервера: Minecraft 26.3, Fabric Loader 0.20.1.
Сервер работает на Paper, поэтому моды через сервер не раздаются: пак обновляется через лаунчер.

| Файл | Зачем |
| --- | --- |
| `modrinth.index.json` | Список модов с хешами. |
| `FriendsMC-26.3-client.mrpack` | Пак для игроков, собирается из индекса. |
| `build.py` | Проверяет индекс и собирает пак. |

## Где лежит пак

Исходники и релизы: https://github.com/levichlev/FriendsMC

Постоянная ссылка на свежую версию:

    https://github.com/levichlev/FriendsMC/releases/latest/download/FriendsMC-26.3-client.mrpack

## Обновление у игрока

PineconeMC → открыть инстанс → вкладка **Modrinth**.

- Один раз: вставить постоянную ссылку в поле **URL**.
- Дальше: нажимать **Update Pack**. Инстанс добавлять заново не нужно.

Без ссылки можно обновиться из файла: **Update From File** → выбрать `.mrpack`.

Лаунчер докачивает только изменённые файлы, удаляет исчезнувшие из пака и не трогает сейвы, вейпоинты и `config/`.

## Сменить набор модов

1. Впиши мод в `modrinth.index.json` (`path`, `hashes.sha1`, `hashes.sha512`, `downloads`) и подними `versionId`.
2. Собери и проверь пак:

       python3 build.py --check

3. Выпусти версию (метка релиза равна `versionId`, имя файла не менять — по нему работает постоянная ссылка):

       gh release create v1.1.0 --title "1.1.0" --notes "Что изменилось" FriendsMC-26.3-client.mrpack
