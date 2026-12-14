## Сборка приложения

```shell
uv run -m scripts.builder --path main.py --icon-path <icon/path> --onefile --additional-files <assets/path>
```

## Публикация релиза
```shell
uv run -m scripts.release --tag "<tag>" --assets <assets/path>
```