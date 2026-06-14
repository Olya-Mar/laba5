import csv
import os
import time
import shutil
import sys

INPUT_FILE = "data.csv"
OUTPUT_FILE = "sorted.txt"
CHUNK_ROWS = 1_000_000
TEMP_FOLDER = "temp_chunks"


def to_number_if_possible(s):
    try:
        return int(s)
    except:
        pass
    try:
        return float(s)
    except:
        pass
    return s


def get_sort_key(row, sort_column):
    value = row[sort_column]
    return to_number_if_possible(value)


def split_and_sort(sort_column, reverse=False):
    print(flush=True)
    print("=" * 50, flush=True)
    print("ЭТАП 1: РАЗБИЕНИЕ НА КУСКИ", flush=True)
    if reverse:
        print("  (сортировка по убыванию)", flush=True)
    print("=" * 50, flush=True)

    if not os.path.exists(TEMP_FOLDER):
        os.makedirs(TEMP_FOLDER)

    start_time = time.time()

    big_file = open(INPUT_FILE, "r", encoding="utf-8")
    reader = csv.reader(big_file)
    header = next(reader)

    temp_files = []
    buffer = []
    total_rows_read = 0
    chunk_number = 0

    for row in reader:
        buffer.append(row)
        total_rows_read += 1

        if len(buffer) >= CHUNK_ROWS:
            chunk_number += 1
            buffer.sort(key=lambda r: get_sort_key(r, sort_column), reverse=reverse)

            temp_filename = os.path.join(TEMP_FOLDER, f"chunk_{chunk_number}.csv")
            temp_file = open(temp_filename, "w", newline="", encoding="utf-8")
            temp_writer = csv.writer(temp_file)
            temp_writer.writerows(buffer)
            temp_file.close()

            temp_files.append(temp_filename)
            buffer = []

            print(f"  Кусок {chunk_number} готов | Всего строк: {total_rows_read:,} | Прошло секунд: {int(time.time() - start_time)}", flush=True)

    if len(buffer) > 0:
        chunk_number += 1
        buffer.sort(key=lambda r: get_sort_key(r, sort_column), reverse=reverse)

        temp_filename = os.path.join(TEMP_FOLDER, f"chunk_{chunk_number}.csv")
        temp_file = open(temp_filename, "w", newline="", encoding="utf-8")
        temp_writer = csv.writer(temp_file)
        temp_writer.writerows(buffer)
        temp_file.close()

        temp_files.append(temp_filename)

    big_file.close()

    end_time_split = time.time()
    print(flush=True)
    print(f"Разбиение закончено!", flush=True)
    print(f"  Количество кусков: {chunk_number}", flush=True)
    print(f"  Всего строк: {total_rows_read:,}", flush=True)
    print(f"  Время: {int(end_time_split - start_time)} секунд", flush=True)

    return temp_files, header, sort_column, end_time_split, reverse


def merge_files(temp_files, header, sort_column, end_time_split, reverse=False):
    print(flush=True)
    print("=" * 50, flush=True)
    print("ЭТАП 2: СЛИЯНИЕ КУСКОВ", flush=True)
    if reverse:
        print("  (по убыванию — ищем максимум)", flush=True)
    print("=" * 50, flush=True)

    # Открываем все файлы
    opened_files = []
    opened_readers = []
    for fname in temp_files:
        f = open(fname, "r", encoding="utf-8")
        reader = csv.reader(f)
        opened_files.append(f)
        opened_readers.append(reader)

    # Читаем первую строку из каждого файла
    current_data = []  # [ключ, строка, индекс_файла]
    for i in range(len(opened_readers)):
        try:
            row = next(opened_readers[i])
            key = get_sort_key(row, sort_column)
            current_data.append([key, row, i])
        except StopIteration:
            pass  # Пустой файл — не добавляем

    out_file = open(OUTPUT_FILE, "w", newline="", encoding="utf-8")
    out_writer = csv.writer(out_file)
    out_writer.writerow(header)

    written = 0
    last_progress_time = time.time()
    
    print(f"  Начало слияния | Файлов: {len(current_data)}", flush=True)

    while len(current_data) > 0:
        # Ищем минимум (или максимум для reverse)
        best_index = 0
        best_key = current_data[0][0]

        for i in range(1, len(current_data)):
            current_key = current_data[i][0]
            
            if reverse:
                if current_key > best_key:
                    best_key = current_key
                    best_index = i
            else:
                if current_key < best_key:
                    best_key = current_key
                    best_index = i

        # Записываем лучшую строку
        out_writer.writerow(current_data[best_index][1])
        written += 1

        # Читаем следующую строку из этого же файла
        file_idx = current_data[best_index][2]
        try:
            next_row = next(opened_readers[file_idx])
            next_key = get_sort_key(next_row, sort_column)
            current_data[best_index] = [next_key, next_row, file_idx]
        except StopIteration:
            # Файл закончился — УДАЛЯЕМ его из списка
            current_data.pop(best_index)

        # Прогресс каждые 5 секунд
        now = time.time()
        if now - last_progress_time >= 5:
            print(f"  Записано: {written:,} | Осталось файлов: {len(current_data)} | Прошло: {int(now - end_time_split)}с", flush=True)
            last_progress_time = now

    out_file.close()
    for f in opened_files:
        f.close()

    end_time_merge = time.time()
    print(flush=True)
    print(f"Слияние закончено!", flush=True)
    print(f"  Записано строк: {written:,}", flush=True)
    print(f"  Время: {int(end_time_merge - end_time_split)} секунд", flush=True)

    return end_time_merge


def main():
    reverse = False
    if len(sys.argv) > 1:
        choice = int(sys.argv[1])
        if len(sys.argv) > 2 and sys.argv[2] == "--reverse":
            reverse = True
    else:
        choice = int(input().strip())
    
    sort_column = choice - 1

    total_start = time.time()

    try:
        temp_files, header, sort_column, end_split, reverse = split_and_sort(sort_column, reverse)
        end_merge = merge_files(temp_files, header, sort_column, end_split, reverse)
    finally:
        if os.path.exists(TEMP_FOLDER):
            shutil.rmtree(TEMP_FOLDER)
            print(flush=True)
            print("Временные файлы удалены!", flush=True)

    total_time = time.time() - total_start

    print(flush=True)
    print("=" * 50, flush=True)
    print("ГОТОВО!", flush=True)
    if reverse:
        print("  Порядок: по убыванию", flush=True)
    else:
        print("  Порядок: по возрастанию", flush=True)
    print(f"  Исходный файл: {INPUT_FILE}", flush=True)
    print(f"  Отсортированный файл: {OUTPUT_FILE}", flush=True)
    print(f"  Время разбиения: {int(end_split - total_start)} секунд", flush=True)
    print(f"  Время слияния: {int(end_merge - end_split)} секунд", flush=True)
    print(f"  Общее время: {int(total_time)} секунд ({total_time/60:.1f} минут)", flush=True)
    print("=" * 50, flush=True)


if __name__ == "__main__":
    main()