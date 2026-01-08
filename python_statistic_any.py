import os
import glob
import re

def analyze_baby_names():
    print("=" * 60)
    print("АНАЛИЗ ИМЕН (версия с выбором имени)")
    print("=" * 60)
    
    # Запрашиваем имя у пользователя
    target_name = input("Введите имя для анализа (например, John, Anna): ").strip()
    if not target_name:
        print("❌ Имя не введено. Завершение программы.")
        return
    
    print(f"\n🔍 Анализ имени: {target_name}")
    print("-" * 40)
    
    # Запрашиваем пол имени
    while True:
        gender_input = input(f"Укажите пол имени '{target_name}' (M - мужской, F - женский, A - любой): ").upper().strip()
        if gender_input in ['M', 'F', 'A']:
            target_gender = gender_input
            break
        else:
            print("❌ Пожалуйста, введите M, F или A")
    
    # Ищем файлы
    csv_files = glob.glob("data/*.csv")
    if not csv_files:
        print("❌ Нет CSV файлов в папке data/")
        return
    
    print(f"📁 Найдено файлов: {len(csv_files)}")
    
    # Результаты
    results = {
        'all_ranks': {},  # Ранги по годам
        'best_rank': 9999,
        'best_year': None,
        'worst_rank': 0,
        'worst_year': None,
        'ranks': [],  # Все ранги
        'years': [],  # Все годы
        'male_ranks': [],  # Ранги среди мужских имен (если это мужское имя)
        'male_years': []   # Годы для мужских рангов
    }
    
    found_in_years = 0
    
    for file_path in csv_files:
        try:
            # Извлекаем год из имени файла
            filename = os.path.basename(file_path)
            match = re.search(r'\d{4}', filename)
            if not match:
                print(f"⚠️ Не могу определить год: {filename}")
                continue
            
            year = int(match.group())
            
            # Открываем файл
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
            
            # Счетчики
            current_rank = 0
            name_found = False
            name_rank = None
            name_male_rank = None
            
            # Переменные для поиска мужских имен
            first_male_position = None
            
            # Читаем каждую строку
            for line_num, line in enumerate(lines, 1):
                line = line.strip()
                if not line:
                    continue
                
                # Разделяем строку
                parts = line.split(',')
                if len(parts) < 3:
                    continue
                
                # Получаем данные
                name = parts[0].strip()
                gender = parts[1].strip().upper()
                
                # Увеличиваем ранг
                current_rank += 1
                
                # Находим первую мужскую позицию
                if gender == 'M' and first_male_position is None:
                    first_male_position = current_rank
                
                # Проверяем наше имя
                name_upper = name.upper()
                target_name_upper = target_name.upper()
                
                # Проверяем совпадение имени
                if name_upper == target_name_upper:
                    # Проверяем пол, если задан конкретный
                    if target_gender == 'A' or gender == target_gender:
                        name_found = True
                        name_rank = current_rank
                        
                        # Если это мужское имя и мы нашли мужской раздел
                        if gender == 'M' and first_male_position is not None:
                            name_male_rank = current_rank - first_male_position + 1
                        
                        break
            
            if name_found:
                found_in_years += 1
                print(f"📊 {year} год: найдено! Ранг: {name_rank}", end="")
                
                # Записываем результаты
                results['all_ranks'][year] = name_rank
                results['ranks'].append(name_rank)
                results['years'].append(year)
                
                # Обновляем лучший/худший ранг
                if name_rank < results['best_rank']:
                    results['best_rank'] = name_rank
                    results['best_year'] = year
                
                if name_rank > results['worst_rank']:
                    results['worst_rank'] = name_rank
                    results['worst_year'] = year
                
                # Записываем мужской ранг, если есть
                if name_male_rank is not None:
                    results['male_ranks'].append(name_male_rank)
                    results['male_years'].append(year)
                    print(f" (среди мужских: {name_male_rank})")
                else:
                    print()
            else:
                print(f"📊 {year} год: не найдено")
            
        except Exception as e:
            print(f"  ❌ Ошибка в файле {filename}: {e}")
    
    # Вычисляем средние
    if results['ranks']:
        avg_rank = sum(results['ranks']) / len(results['ranks'])
        
        # Если есть мужские ранги, вычисляем среднее среди мужских
        if results['male_ranks']:
            avg_male_rank = sum(results['male_ranks']) / len(results['male_ranks'])
        else:
            avg_male_rank = None
    else:
        avg_rank = None
        avg_male_rank = None
    
    # Вывод результатов
    print("\n" + "=" * 60)
    print(f"📈 РЕЗУЛЬТАТЫ ДЛЯ ИМЕНИ: {target_name}")
    print("=" * 60)
    
    if found_in_years > 0:
        print(f"✅ Имя найдено в {found_in_years} годах из {len(csv_files)}")
        
        # Общая статистика
        print(f"\n📊 Общая статистика:")
        print(f"   🏆 Лучший ранг: #{results['best_rank']} в {results['best_year']} году")
        print(f"   📉 Худший ранг: #{results['worst_rank']} в {results['worst_year']} году")
        print(f"   📈 Средний ранг: #{avg_rank:.3f}")
        
        # Статистика среди мужских имен (если применимо)
        if results['male_ranks']:
            print(f"\n📊 Среди мужских имен:")
            print(f"   📈 Средний ранг среди мужских: #{avg_male_rank:.3f}")
            
            best_male_rank = min(results['male_ranks'])
            worst_male_rank = max(results['male_ranks'])
            best_male_year = results['male_years'][results['male_ranks'].index(best_male_rank)]
            worst_male_year = results['male_years'][results['male_ranks'].index(worst_male_rank)]
            print(f"   🎯 Лучше всего: #{best_male_rank} в {best_male_year}")
            print(f"   📉 Хуже всего: #{worst_male_rank} в {worst_male_year}")
        
        # Таблица по годам
        print("\n" + "=" * 60)
        print("📋 ТАБЛИЦА ПО ГОДАМ:")
        print("=" * 60)
        
        if results['all_ranks']:
            print(f"\n  Год   | {target_name}")
            print("  " + "-" * 20)
            
            for year in sorted(results['all_ranks'].keys()):
                rank = results['all_ranks'][year]
                print(f"  {year:6} | #{rank}")
        
        # График популярности (текстовый)
        print("\n" + "=" * 60)
        print("📊 ГРАФИК ПОПУЛЯРНОСТИ:")
        print("=" * 60)
        
        if results['all_ranks']:
            max_rank = max(results['all_ranks'].values())
            min_rank = min(results['all_ranks'].values())
            
            # Нормализуем для отображения (чем меньше ранг, тем популярнее)
            print(f"\n  (1 = самое популярное, {max_rank} = наименее популярное)")
            
            for year in sorted(results['all_ranks'].keys()):
                rank = results['all_ranks'][year]
                # Инвертируем для отображения (чем выше столбец, тем популярнее)
                popularity = max_rank - rank + 1
                bar_length = int((popularity / max_rank) * 50)
                
                print(f"  {year}: {'█' * bar_length} #{rank}")
        
        # Экспорт данных
        export_choice = input("\n💾 Экспортировать данные в файл? (Y/N): ").upper()
        if export_choice == 'Y':
            export_filename = f"{target_name}_analysis.txt"
            with open(export_filename, 'w', encoding='utf-8') as f:
                f.write(f"АНАЛИЗ ИМЕНИ: {target_name}\n")
                f.write("=" * 50 + "\n\n")
                f.write(f"Найдено в {found_in_years} годах\n")
                f.write(f"Лучший ранг: #{results['best_rank']} в {results['best_year']}\n")
                f.write(f"Худший ранг: #{results['worst_rank']} в {results['worst_year']}\n")
                f.write(f"Средний ранг: #{avg_rank:.3f}\n\n")
                f.write("Таблица по годам:\n")
                f.write("Год    | Ранг\n")
                f.write("-" * 15 + "\n")
                for year in sorted(results['all_ranks'].keys()):
                    f.write(f"{year:6} | #{results['all_ranks'][year]}\n")
            
            print(f"✅ Данные экспортированы в файл: {export_filename}")
    
    else:
        print(f"\n❌ Имя '{target_name}' не найдено ни в одном файле.")
        print("Возможные причины:")
        print("1. Имя написано с ошибкой")
        print("2. Имя не входит в популярные имена")
        print("3. Указан неверный пол")
    
    print("\n" + "=" * 60)
    print("✅ АНАЛИЗ ЗАВЕРШЕН!")
    print("=" * 60)
    
    # Возможность анализа другого имени
    another = input("\n🔍 Проанализировать другое имя? (Y/N): ").upper()
    if another == 'Y':
        print("\n" * 2)
        analyze_baby_names()

# Запуск программы
if __name__ == "__main__":
    analyze_baby_names()
    input("\nНажмите Enter для выхода...")