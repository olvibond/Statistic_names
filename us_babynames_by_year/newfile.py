import os
import glob
import re

def analyze_baby_names():
    """Полный анализ без использования pandas"""
    
    print("=" * 60)
    print("АНАЛИЗ ИМЕН ДЕТЕЙ (версия без pandas)")
    print("=" * 60)
    
    # Ищем папку data
    data_dir = "data/"
    if not os.path.exists(data_dir):
        # Пробуем найти CSV файлы в текущей папке
        csv_files = glob.glob("yob*.csv")
        if not csv_files:
            print("❌ Ошибка: Не найдены CSV файлы!")
            print("Поместите файлы в папку 'data/' или в текущую папку")
            print("Имена файлов: yob1893.csv, yob1894.csv и т.д.")
            return
        data_dir = "./"  # Файлы в текущей папке
    else:
        csv_files = glob.glob(os.path.join(data_dir, "yob*.csv"))
    
    if not csv_files:
        print("❌ Не найдено CSV файлов!")
        return
    
    print(f"📁 Найдено файлов: {len(csv_files)}")
    
    # Структура для хранения результатов
    results = {
        'Genevieva': {
            'best_rank': float('inf'),  # Бесконечность как начальное значение
            'best_year': None,
            'all_ranks': {}  # год: ранг
        },
        'Mich': {
            'best_male_rank': float('inf'),
            'best_year': None,
            'all_ranks': {}
        },
        'Susan': {
            'ranks': [],  # список всех рангов
            'years': []   # соответствующие года
        },
        'Robert': {
            'ranks': [],
            'years': []
        }
    }
    
    # Обрабатываем каждый файл
    for file_path in sorted(csv_files):
        try:
            # Извлекаем год из имени файла
            filename = os.path.basename(file_path)
            year_match = re.search(r'\d{4}', filename)
            if not year_match:
                print(f"⚠️ Не могу определить год из имени файла: {filename}")
                continue
                
            year = int(year_match.group())
            print(f"\n📊 Обрабатываю {filename} ({year} год)...")
            
            # Переменные для текущего файла
            first_male_rank = None
            found_male = False
            
            # Читаем файл построчно
            with open(file_path, 'r', encoding='utf-8') as file:
                line_number = 0
                
                for line in file:
                    line_number += 1
                    line = line.strip()
                    
                    # Пропускаем пустые строки
                    if not line:
                        continue
                    
                    # Разделяем по запятой
                    parts = line.split(',')
                    if len(parts) < 4:
                        print(f"  ⚠️ Строка {line_number}: неверный формат")
                        continue
                    
                    # Парсим данные
                    try:
                        rank = int(parts[0].strip())
                        name = parts[1].strip()
                        gender = parts[2].strip().upper()
                        # count = int(parts[3].strip())  # Не используем
                    except ValueError:
                        continue
                    
                    # Определяем первый мужской ранг в файле
                    if gender == 'M' and first_male_rank is None:
                        first_male_rank = rank
                        found_male = True
                    
                    # 1. Genevieva (женское)
                    if name.upper() == 'GENEVIVA' and gender == 'F':
                        results['Genevieva']['all_ranks'][year] = rank
                        if rank < results['Genevieva']['best_rank']:
                            results['Genevieva']['best_rank'] = rank
                            results['Genevieva']['best_year'] = year
                    
                    # 2. Susan (женское)
                    elif name.upper() == 'SUSAN' and gender == 'F':
                        results['Susan']['ranks'].append(rank)
                        results['Susan']['years'].append(year)
                    
                    # 3. Robert (мужское)
                    elif name.upper() == 'ROBERT' and gender == 'M':
                        results['Robert']['ranks'].append(rank)
                        results['Robert']['years'].append(year)
                    
                    # 4. Mich (мужское)
                    elif name.upper() == 'MICH' and gender == 'M':
                        if first_male_rank is not None:
                            # Рассчитываем ранг среди мужских имен
                            male_absolute_rank = rank - first_male_rank + 1
                            results['Mich']['all_ranks'][year] = male_absolute_rank
                            
                            if male_absolute_rank < results['Mich']['best_male_rank']:
                                results['Mich']['best_male_rank'] = male_absolute_rank
                                results['Mich']['best_year'] = year
                        else:
                            # Если почему-то не нашли первый мужской ранг
                            results['Mich']['all_ranks'][year] = rank
                            if rank < results['Mich']['best_male_rank']:
                                results['Mich']['best_male_rank'] = rank
                                results['Mich']['best_year'] = year
                
                # Если в файле не было мужских имен
                if not found_male:
                    print(f"  ⚠️ В файле {filename} не найдено мужских имен")
                    
        except Exception as e:
            print(f"❌ Ошибка при обработке файла {filename}: {str(e)}")
            continue
    
    # Вычисляем средние значения
    if results['Susan']['ranks']:
        avg_susan = sum(results['Susan']['ranks']) / len(results['Susan']['ranks'])
    else:
        avg_susan = None
    
    if results['Robert']['ranks']:
        avg_robert = sum(results['Robert']['ranks']) / len(results['Robert']['ranks'])
    else:
        avg_robert = None
    
    # Вывод результатов
    print("\n" + "=" * 60)
    print("РЕЗУЛЬТАТЫ АНАЛИЗА:")
    print("=" * 60)
    
    # Genevieva
    if results['Genevieva']['best_year'] is not None:
        print(f"\n1. 👧 GENEVIEVA (женское имя):")
        print(f"   ✅ Лучший ранг: {results['Genevieva']['best_rank']}")
        print(f"   📅 Год с лучшим рангом: {results['Genevieva']['best_year']}")
        print(f"   📊 Найдено в {len(results['Genevieva']['all_ranks'])} годах")
    else:
        print("\n1. 👧 GENEVIEVA: ❌ не найдено ни в одном файле")
    
    # Mich
    if results['Mich']['best_year'] is not None:
        print(f"\n2. 👦 MICH (мужское имя, ранг среди мужских):")
        print(f"   ✅ Лучший ранг: {results['Mich']['best_male_rank']}")
        print(f"   📅 Год с лучшим рангом: {results['Mich']['best_year']}")
        print(f"   📊 Найдено в {len(results['Mich']['all_ranks'])} годах")
    else:
        print("\n2. 👦 MICH: ❌ не найдено ни в одном файле")
    
    # Susan
    if avg_susan is not None:
        print(f"\n3. 👧 SUSAN (женское имя):")
        print(f"   📊 Средний ранг: {avg_susan:.2f}")
        print(f"   📈 Найдено в {len(results['Susan']['ranks'])} годах")
        
        # Можно показать минимум и максимум
        if results['Susan']['ranks']:
            min_rank = min(results['Susan']['ranks'])
            max_rank = max(results['Susan']['ranks'])
            min_year = results['Susan']['years'][results['Susan']['ranks'].index(min_rank)]
            max_year = results['Susan']['years'][results['Susan']['ranks'].index(max_rank)]
            print(f"   🎯 Лучший ранг: {min_rank} (в {min_year} году)")
            print(f"   📉 Худший ранг: {max_rank} (в {max_year} году)")
    else:
        print("\n3. 👧 SUSAN: ❌ не найдено ни в одном файле")
    
    # Robert
    if avg_robert is not None:
        print(f"\n4. 👦 ROBERT (мужское имя):")
        print(f"   📊 Средний ранг: {avg_robert:.2f}")
        print(f"   📈 Найдено в {len(results['Robert']['ranks'])} годах")
        
        if results['Robert']['ranks']:
            min_rank = min(results['Robert']['ranks'])
            max_rank = max(results['Robert']['ranks'])
            min_year = results['Robert']['years'][results['Robert']['ranks'].index(min_rank)]
            max_year = results['Robert']['years'][results['Robert']['ranks'].index(max_rank)]
            print(f"   🎯 Лучший ранг: {min_rank} (в {min_year} году)")
            print(f"   📉 Худший ранг: {max_rank} (в {max_year} году)")
    else:
        print("\n4. 👦 ROBERT: ❌ не найдено ни в одном файле")
    
    # Детальная таблица
    print("\n" + "=" * 60)
    print("ДЕТАЛЬНАЯ ТАБЛИЦА (год → ранг):")
    print("=" * 60)
    
    # Собираем все года
    all_years = set()
    all_years.update(results['Genevieva']['all_ranks'].keys())
    all_years.update(results['Mich']['all_ranks'].keys())
    all_years.update(results['Susan']['years'])
    all_years.update(results['Robert']['years'])
    
    if all_years:
        print("\n{:^6} | {:^10} | {:^8} | {:^8} | {:^8}".format(
            "Год", "Genevieva", "Mich", "Susan", "Robert"))
        print("-" * 55)
        
        for year in sorted(all_years):
            g = results['Genevieva']['all_ranks'].get(year, "-")
            m = results['Mich']['all_ranks'].get(year, "-")
            
            # Ищем Susan для этого года
            s = "-"
            for y, r in zip(results['Susan']['years'], results['Susan']['ranks']):
                if y == year:
                    s = r
                    break
            
            # Ищем Robert для этого года
            r = "-"
            for y, rank in zip(results['Robert']['years'], results['Robert']['ranks']):
                if y == year:
                    r = rank
                    break
            
            print("{:6} | {:10} | {:8} | {:8} | {:8}".format(
                year, g, m, s, r))
    
    # Статистика
    print("\n" + "=" * 60)
    print("СТАТИСТИКА:")
    print("=" * 60)
    print(f"Всего обработано файлов: {len(csv_files)}")
    print(f"Всего уникальных лет с данными: {len(all_years)}")
    
    # Проверка корректности данных
    print("\n" + "=" * 60)
    print("ПРОВЕРКА КОРРЕКТНОСТИ ДАННЫХ:")
    print("=" * 60)
    
    # Проверяем, что ранги Genevieva - это действительно женские ранги
    if results['Genevieva']['all_ranks']:
        sample_year = next(iter(results['Genevieva']['all_ranks']))
        print(f"Пример: Genevieva в {sample_year} году имеет ранг {results['Genevieva']['all_ranks'][sample_year]}")
        print("✓ Это абсолютный ранг среди всех имен (меньше = лучше)")
    
    if results['Mich']['all_ranks']:
        sample_year = next(iter(results['Mich']['all_ranks']))
        print(f"Пример: Mich в {sample_year} году имеет ранг {results['Mich']['all_ranks'][sample_year]}")
        print("✓ Это ранг среди мужских имен (1 = самое популярное мужское имя)")

# Запуск программы
if __name__ == "__main__":
    analyze_baby_names()
    
    # Для Pydroid на телефоне - ждем нажатия Enter
    try:
        input("\nНажмите Enter для выхода...")
    except:
        pass  # Если запускаем не в интерактивном режиме