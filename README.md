# rt-transfer

Скачивание CSV из Review Tool и загрузка туда одной версии с результатами.

Скачивание взято из inexlib (`ExportImagesData`, `ExportVersion`, `ExportEvents`). Загрузка взята из `plate_feature_detector/upload_to_rt`: файл `rt_<project_id>.txt` отправляется на `VersionUploadExt`.

Логин и пароль общие и читаются из окружения, а не из конфигов:

```bash
export RT_USERNAME='...'
export RT_PASSWORD='...'
# необязательно, по умолчанию https://reviewtool.homeip.net/ReviewTool
export RT_BASE_URL='https://reviewtool.homeip.net/ReviewTool'
```

Их можно держать в `~/.bashrc`.

## Конфиги

Параметры скачивания и загрузки не пересекаются, поэтому это два файла.

- `configs/download.yaml` — список проектов и папка, куда класть CSV. `cache_minutes: 0` скачивает заново при каждом запуске.
- `configs/upload.yaml` — один проект, папка с `rt_<project_id>.txt`, имя и описание версии.

## Запуск

Из корня репозитория, в окружении, где стоят зависимости (`pip install -r requirements.txt`, либо уже готовый `lpr_env`):

```bash
bash download.sh
bash upload.sh
```

Скачанный CSV проекта сохраняется как `<output_dir>/<project_id>.csv`. Пустой ответ и страница ошибки на диск не пишутся.
