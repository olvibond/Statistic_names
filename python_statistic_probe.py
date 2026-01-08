import os
import glob
import re

def analyze_baby_names():
    print("=" * 60)
    print("АНАЛИЗ ИМЕН (исправленная версия)")
    print("=" * 60)
    
    # Ищем файлы
    csv_files = glob.glob("data/*.csv")
    if not csv_files:
        print("❌ Нет CSV файлов в папке data/")
        return
    
    print(f"📁 Найдено файлов: {len(csv_files)}")
    
    # Результаты
    results = {
        'Genevieve': {'best_rank': 9999, 'best_year': None, 'all_ranks': {}},
        'Mich': {'best_rank': 9999, 'best_year': None, 'all_ranks': {}},
        'Susan': {'ranks': [], 'years': []},
        'Robert': {'ranks': [], 'years': []}
    }
    
    for file_path in csv_files:
        try:
            # Извлекаем год из имени файла
            filename = os.path.basename(file_path)
            match = re.search(r'\d{4}', filename)
            if not match:
                print(f"⚠️ Не могу определить год: {filename}")
                continue
            
            year = int(match.group())
            print(f"\n📊 {filename} ({year} год)...")
            
            # Открываем файл
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
            
            # Счетчики
            female_count = 0
            male_count = 0
            current_rank = 0
            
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
                # count = int(parts[2].strip())  # Не используем
                
                # Увеличиваем ранг
                current_rank += 1
                
                # Считаем разделы и находим первую мужскую позицию
                if gender == 'F':
                    female_count += 1
                elif gender == 'M':
                    male_count += 1
                    if first_male_position is None:
                        first_male_position = current_rank
                
                # Проверяем наши имена
                name_upper = name.upper()
                
                # Genevieve (женское) - ИСПРАВЛЕНО!
                if name_upper == 'GENEVIEVE' and gender == 'F':
                    results['Genevieve']['all_ranks'][year] = current_rank
                    if current_rank < results['Genevieve']['best_rank']:
                        results['Genevieve']['best_rank'] = current_rank
                        results['Genevieve']['best_year'] = year
                    print(f"  ✅ Genevieve найдена! Ранг: {current_rank}")
                
                # Susan (женское)
                elif name_upper == 'SUSAN' and gender == 'F':
                    results['Susan']['ranks'].append(current_rank)
                    results['Susan']['years'].append(year)
                    print(f"  ✅ Susan найдена! Ранг: {current_rank}")
                
                # Robert (мужское) - ИСПРАВЛЕНО!
                elif name_upper == 'ROBERT' and gender == 'M':
                    if first_male_position is not None:
                        # Ранг среди мужских имен
                        male_rank = current_rank - first_male_position + 1
                        results['Robert']['ranks'].append(male_rank)
                    else:
                        # Если почему-то не нашли мужской раздел
                        results['Robert']['ranks'].append(current_rank)
                    results['Robert']['years'].append(year)
                    print(f"  ✅ Robert найден! Ранг: {current_rank}")
                
                # Mich (мужское) - ИСПРАВЛЕНО!
                elif name_upper == 'MICH' and gender == 'M':
                    if first_male_position is not None:
                        # Ранг среди мужских имен
                        male_rank = current_rank - first_male_position + 1
                        results['Mich']['all_ranks'][year] = male_rank
                        if male_rank < results['Mich']['best_rank']:
                            results['Mich']['best_rank'] = male_rank
                            results['Mich']['best_year'] = year
                        print(f"  ✅ Mich найден! Мужской ранг: {male_rank}")
                    else:
                        # Если почему-то не нашли мужской раздел
                        results['Mich']['all_ranks'][year] = current_rank
                        if current_rank < results['Mich']['best_rank']:
                            results['Mich']['best_rank'] = current_rank
                            results['Mich']['best_year'] = year
                        print(f"  ⚠️ Mich найден, но мужской раздел не определен! Ранг: {current_rank}")
            
            print(f"  📈 Итого: {female_count} женских, {male_count} мужских имен")
            if first_male_position:
                print(f"  🔢 Мужские имена начинаются с позиции: {first_male_position}")
            
        except Exception as e:
            print(f"  ❌ Ошибка: {e}")
            import traceback
            traceback.print_exc()
    
    # Вычисляем средние для Robert (среди мужских имен)
    if results['Robert']['ranks']:
        avg_robert = sum(results['Robert']['ranks']) / len(results['Robert']['ranks'])
    else:
        avg_robert = None
    
    # Вывод результатов
    print("\n" + "=" * 60)
    print("📈 РЕЗУЛЬТАТЫ:")
    print("=" * 60)
    
    # Genevieve - ИСПРАВЛЕНО имя!
    if results['Genevieve']['best_year']:
        print(f"\n1. 👧 Genevieve (женское имя):")
        print(f"   🏆 Лучший ранг: #{results['Genevieve']['best_rank']}")
        print(f"   📅 В {results['Genevieve']['best_year']} году")
        print(f"   📊 Найдена в {len(results['Genevieve']['all_ranks'])} годах")
        print(f"   📝 Чем меньше ранг, тем популярнее имя!")
    else:
        print("\n1. 👧 Genevieve: ❌ не найдена")
    
    # Mich - теперь правильно считает среди мужских
    if results['Mich']['best_year']:
        print(f"\n2. 👦 Mich (мужское имя):")
        print(f"   🏆 Лучший ранг среди мужских имен: #{results['Mich']['best_rank']}")
        print(f"   📅 В {results['Mich']['best_year']} году")
        print(f"   📊 Найден в {len(results['Mich']['all_ranks'])} годах")
        print(f"   📝 1 = самое популярное мужское имя в том году")
    else:
        print("\n2. 👦 Mich: ❌ не найден")
    
    # Susan
    if results['Susan']['ranks']:
        avg_susan = sum(results['Susan']['ranks']) / len(results['Susan']['ranks'])
        print(f"\n3. 👧 Susan (женское имя):")
        print(f"   📊 Средний ранг: #{avg_susan:.3f}")
        print(f"   📈 Найдена в {len(results['Susan']['ranks'])} годах")
        
        best_rank = min(results['Susan']['ranks'])
        worst_rank = max(results['Susan']['ranks'])
        best_year = results['Susan']['years'][results['Susan']['ranks'].index(best_rank)]
        worst_year = results['Susan']['years'][results['Susan']['ranks'].index(worst_rank)]
        print(f"   🎯 Лучше всего: #{best_rank} в {best_year}")
        print(f"   📉 Хуже всего: #{worst_rank} в {worst_year}")
    else:
        print("\n3. 👧 Susan: ❌ не найдена")
    
    # Robert - теперь правильно считает среди мужских
    if avg_robert is not None:
        print(f"\n4. 👦 Robert (мужское имя):")
        print(f"   📊 Средний ранг среди мужских имен: #{avg_robert:.3f}")
        print(f"   📈 Найден в {len(results['Robert']['ranks'])} годах")
        
        best_rank = min(results['Robert']['ranks'])
        worst_rank = max(results['Robert']['ranks'])
        best_year = results['Robert']['years'][results['Robert']['ranks'].index(best_rank)]
        worst_year = results['Robert']['years'][results['Robert']['ranks'].index(worst_rank)]
        print(f"   🎯 Лучше всего: #{best_rank} в {best_year}")
        print(f"   📉 Хуже всего: #{worst_rank} в {worst_year}")
    else:
        print("\n4. 👦 Robert: ❌ не найден")
    
    # Таблица по годам
    print("\n" + "=" * 60)
    print("📋 ТАБЛИЦА ПО ГОДАМ:")
    print("=" * 60)
    
    all_years = set()
    all_years.update(results['Genevieve']['all_ranks'].keys())
    all_years.update(results['Mich']['all_ranks'].keys())
    all_years.update(results['Susan']['years'])
    all_years.update(results['Robert']['years'])
    
    if all_years:
        print("\n  Год   | Genevieve | Mich(муж) | Susan  | Robert(муж)")
        print("  " + "-" * 50)
        
        for year in sorted(all_years):
            g = results['Genevieve']['all_ranks'].get(year, "-")
            m = results['Mich']['all_ranks'].get(year, "-")
            
            s = "-"
            for y, r in zip(results['Susan']['years'], results['Susan']['ranks']):
                if y == year:
                    s = r
                    break
            
            r = "-"
            for y, rank in zip(results['Robert']['years'], results['Robert']['ranks']):
                if y == year:
                    r = rank
                    break
            
            print(f"  {year:6} | {str(g):9} | {str(m):9} | {str(s):6} | {str(r):10}")
    
    print("\n" + "=" * 60)
    print("✅ АНАЛИЗ ЗАВЕРШЕН!")
    print("=" * 60)
    
    # Пояснение
    print("\n" + "=" * 60)
    print("📝 ПОЯСНЕНИЕ:")
    print("=" * 60)
    print("• Genevieve и Susan: ранг среди ВСЕХ имен")
    print("• Mich и Robert: ранг среди МУЖСКИХ имен")
    print("• Пример: если Mich имеет ранг '3' в 2020 году,")
    print("  значит это 3-е по популярности мужское имя в 2020")
    print("• Чем меньше число - тем популярнее имя")

# Запуск программы
if __name__ == "__main__":
    analyze_baby_names()
    input("\nНажми Enter для выхода...")