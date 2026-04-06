import asyncio
import argparse
import logging
import shutil
from pathlib import Path

# Налаштування логування
logging.basicConfig(
    level=logging.ERROR,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler()]
)

async def copy_file(file_path: Path, output_folder: Path):
    """Асинхронно копіює файл у відповідну підпапку на основі його розширення."""
    try:
        # Отримуємо розширення файлу (без крапки)
        extension = file_path.suffix.lower().lstrip('.')
        if not extension:
            extension = 'other'

        # Створюємо цільову папку для розширення
        target_dir = output_folder / extension
        target_dir.mkdir(parents=True, exist_ok=True)

        # Кінцевий шлях
        target_file_path = target_dir / file_path.name

        # Асинхронне копіювання
        await asyncio.to_thread(shutil.copy2, file_path, target_file_path)
        
    except Exception as e:
        logging.error(f"Помилка при копіюванні файлу {file_path}: {e}")

async def read_folder(source_folder: Path, output_folder: Path):
    """Асинхронно та рекурсивно читає всі файли і запускає копіювання."""
    try:
        tasks = []
        for item in source_folder.iterdir():
            if item.is_dir():
                tasks.append(read_folder(item, output_folder))
            elif item.is_file():
                tasks.append(copy_file(item, output_folder))
        
        if tasks:
            await asyncio.gather(*tasks)
            
    except Exception as e:
        logging.error(f"Помилка при читанні папки {source_folder}: {e}")

def main():
    parser = argparse.ArgumentParser(description="Асинхронне сортування файлів за розширенням.")
    parser.add_argument("-s", "--source", type=str, required=True, help="Шлях до вихідної папки")
    parser.add_argument("-o", "--output", type=str, required=True, help="Шлях до цільової папки")

    args = parser.parse_args()

    source_path = Path(args.source).resolve()
    output_path = Path(args.output).resolve()

    if not source_path.exists() or not source_path.is_dir():
        logging.error(f"Вихідна папка '{source_path}' не існує.")
        return

    print(f"Починаємо сортування файлів з '{source_path}' у '{output_path}'...")
    
    try:
        asyncio.run(read_folder(source_path, output_path))
        print("Сортування успішно завершено!")
    except KeyboardInterrupt:
        print("\nПрограму зупинено.")
    except Exception as e:
        logging.error(f"Критична помилка виконання: {e}")

if __name__ == "__main__":
    main()