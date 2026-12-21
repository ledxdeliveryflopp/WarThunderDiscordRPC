## Сборка приложения

```shell
uv run -m scripts.builder --path main.py --icon-path <icon/path> --onefile --windowed --additional-files <assets/path>
uv run -m scripts.builder --path main.py --icon-path "app_icon.ico" --onefile --windowed --additional-files "notify_img.png" "air_vehicle.yaml" "ground_vehicle.yaml" "settings.yaml" "app_icon.ico"
```

## Публикация релиза
```shell
uv run -m scripts.release --tag "<tag>" --assets <assets/path>
```