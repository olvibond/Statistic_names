import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import java.util.regex.*;
import java.text.DecimalFormat;

public class BabyNamesAnalyzerInteractive {
    
    static class NameAnalysis {
        Map<Integer, Integer> allRanks = new TreeMap<>();
        int bestRank = Integer.MAX_VALUE;
        Integer bestYear = null;
        int worstRank = 0;
        Integer worstYear = null;
        List<Integer> ranks = new ArrayList<>();
        List<Integer> years = new ArrayList<>();
        List<Integer> maleRanks = new ArrayList<>();
        List<Integer> maleYears = new ArrayList<>();
        
        void updateStats(int year, int rank, boolean isMale, Integer firstMalePosition) {
            allRanks.put(year, rank);
            ranks.add(rank);
            years.add(year);
            
            if (rank < bestRank) {
                bestRank = rank;
                bestYear = year;
            }
            
            if (rank > worstRank) {
                worstRank = rank;
                worstYear = year;
            }
            
            if (isMale && firstMalePosition != null) {
                int maleRank = rank - firstMalePosition + 1;
                maleRanks.add(maleRank);
                maleYears.add(year);
            }
        }
    }
    
    public static void main(String[] args) {
        Scanner scanner = new Scanner(System.in);
        boolean analyzeAnother = true;
        
        while (analyzeAnother) {
            analyzeBabyName(scanner);
            
            System.out.print("\n🔍 Проанализировать другое имя? (Y/N): ");
            String choice = scanner.nextLine().trim().toUpperCase();
            analyzeAnother = choice.equals("Y");
            
            if (analyzeAnother) {
                System.out.println("\n".repeat(3));
            }
        }
        
        System.out.print("\nНажмите Enter для выхода...");
        scanner.nextLine();
        scanner.close();
    }
    
    public static void analyzeBabyName(Scanner scanner) {
        printSeparator(60);
        System.out.println("АНАЛИЗ ИМЕН (версия с выбором имени)");
        printSeparator(60);
        
        // Запрашиваем имя у пользователя
        System.out.print("Введите имя для анализа (например, John, Anna): ");
        String targetName = scanner.nextLine().trim();
        
        if (targetName.isEmpty()) {
            System.out.println("❌ Имя не введено. Завершение программы.");
            return;
        }
        
        System.out.println("\n🔍 Анализ имени: " + targetName);
        printSeparator(40);
        
        // Запрашиваем пол имени
        String targetGender;
        while (true) {
            System.out.printf("Укажите пол имени '%s' (M - мужской, F - женский, A - любой): ", targetName);
            String genderInput = scanner.nextLine().trim().toUpperCase();
            
            if (genderInput.equals("M") || genderInput.equals("F") || genderInput.equals("A")) {
                targetGender = genderInput;
                break;
            } else {
                System.out.println("❌ Пожалуйста, введите M, F или A");
            }
        }
        
        // Ищем файлы
        List<Path> csvFiles;
        try {
            csvFiles = Files.list(Paths.get("data"))
                    .filter(path -> path.toString().toLowerCase().endsWith(".csv"))
                    .collect(java.util.stream.Collectors.toList());
        } catch (IOException e) {
            System.out.println("❌ Ошибка при чтении папки data/: " + e.getMessage());
            return;
        }
        
        if (csvFiles.isEmpty()) {
            System.out.println("❌ Нет CSV файлов в папке data/");
            return;
        }
        
        System.out.println("📁 Найдено файлов: " + csvFiles.size());
        
        // Результаты
        NameAnalysis results = new NameAnalysis();
        int foundInYears = 0;
        
        for (Path filePath : csvFiles) {
            try {
                // Извлекаем год из имени файла
                String filename = filePath.getFileName().toString();
                Pattern pattern = Pattern.compile("\\d{4}");
                Matcher matcher = pattern.matcher(filename);
                
                if (!matcher.find()) {
                    System.out.println("⚠️ Не могу определить год: " + filename);
                    continue;
                }
                
                int year = Integer.parseInt(matcher.group());
                
                // Открываем файл
                List<String> lines = Files.readAllLines(filePath, StandardCharsets.UTF_8);
                
                // Переменные для текущего файла
                int currentRank = 0;
                boolean nameFound = false;
                int nameRank = 0;
                Integer firstMalePosition = null;
                
                // Читаем каждую строку
                for (String line : lines) {
                    line = line.trim();
                    if (line.isEmpty()) {
                        continue;
                    }
                    
                    // Разделяем строку
                    String[] parts = line.split(",");
                    if (parts.length < 3) {
                        continue;
                    }
                    
                    // Получаем данные
                    String name = parts[0].trim();
                    String gender = parts[1].trim().toUpperCase();
                    
                    // Увеличиваем ранг
                    currentRank++;
                    
                    // Находим первую мужскую позицию
                    if (gender.equals("M") && firstMalePosition == null) {
                        firstMalePosition = currentRank;
                    }
                    
                    // Проверяем наше имя
                    String nameUpper = name.toUpperCase();
                    String targetNameUpper = targetName.toUpperCase();
                    
                    // Проверяем совпадение имени
                    if (nameUpper.equals(targetNameUpper)) {
                        // Проверяем пол, если задан конкретный
                        if (targetGender.equals("A") || gender.equals(targetGender)) {
                            nameFound = true;
                            nameRank = currentRank;
                            break;
                        }
                    }
                }
                
                if (nameFound) {
                    foundInYears++;
                    System.out.print("📊 " + year + " год: найдено! Ранг: " + nameRank);
                    
                    // Определяем, является ли имя мужским
                    boolean isMale = targetGender.equals("M") || 
                                    (targetGender.equals("A") && firstMalePosition != null);
                    
                    // Обновляем статистику
                    results.updateStats(year, nameRank, isMale, firstMalePosition);
                    
                    // Выводим мужской ранг, если есть
                    if (isMale && firstMalePosition != null) {
                        int maleRank = nameRank - firstMalePosition + 1;
                        System.out.println(" (среди мужских: " + maleRank + ")");
                    } else {
                        System.out.println();
                    }
                } else {
                    System.out.println("📊 " + year + " год: не найдено");
                }
                
            } catch (Exception e) {
                System.out.println("  ❌ Ошибка в файле: " + e.getMessage());
            }
        }
        
        // Вычисляем средние значения
        Double avgRank = null;
        Double avgMaleRank = null;
        
        if (!results.ranks.isEmpty()) {
            avgRank = results.ranks.stream()
                    .mapToInt(Integer::intValue)
                    .average()
                    .orElse(0.0);
            
            if (!results.maleRanks.isEmpty()) {
                avgMaleRank = results.maleRanks.stream()
                        .mapToInt(Integer::intValue)
                        .average()
                        .orElse(0.0);
            }
        }
        
        // Вывод результатов
        printSeparator(60);
        System.out.println("📈 РЕЗУЛЬТАТЫ ДЛЯ ИМЕНИ: " + targetName);
        printSeparator(60);
        
        if (foundInYears > 0) {
            System.out.println("✅ Имя найдено в " + foundInYears + " годах из " + csvFiles.size());
            
            // Общая статистика
            System.out.println("\n📊 Общая статистика:");
            System.out.println("   🏆 Лучший ранг: #" + results.bestRank + " в " + results.bestYear + " году");
            System.out.println("   📉 Худший ранг: #" + results.worstRank + " в " + results.worstYear + " году");
            System.out.printf("   📈 Средний ранг: #%.3f%n", avgRank);
            
            // Статистика среди мужских имен (если применимо)
            if (!results.maleRanks.isEmpty() && avgMaleRank != null) {
                System.out.println("\n📊 Среди мужских имен:");
                System.out.printf("   📈 Средний ранг среди мужских: #%.3f%n", avgMaleRank);
                
                int bestMaleRank = Collections.min(results.maleRanks);
                int worstMaleRank = Collections.max(results.maleRanks);
                int bestMaleYear = results.maleYears.get(results.maleRanks.indexOf(bestMaleRank));
                int worstMaleYear = results.maleYears.get(results.maleRanks.indexOf(worstMaleRank));
                
                System.out.println("   🎯 Лучше всего: #" + bestMaleRank + " в " + bestMaleYear);
                System.out.println("   📉 Хуже всего: #" + worstMaleRank + " в " + worstMaleYear);
            }
            
            // Таблица по годам
            printSeparator(60);
            System.out.println("📋 ТАБЛИЦА ПО ГОДАМ:");
            printSeparator(60);
            
            if (!results.allRanks.isEmpty()) {
                System.out.println("\n  Год   | " + targetName);
                System.out.println("  " + "-".repeat(20));
                
                for (Map.Entry<Integer, Integer> entry : results.allRanks.entrySet()) {
                    System.out.printf("  %-6d | #%d%n", entry.getKey(), entry.getValue());
                }
            }
            
            // График популярности (текстовый)
            printSeparator(60);
            System.out.println("📊 ГРАФИК ПОПУЛЯРНОСТИ:");
            printSeparator(60);
            
            if (!results.allRanks.isEmpty()) {
                int maxRank = Collections.max(results.allRanks.values());
                int minRank = Collections.min(results.allRanks.values());
                
                System.out.println("\n  (1 = самое популярное, " + maxRank + " = наименее популярное)");
                
                for (Map.Entry<Integer, Integer> entry : results.allRanks.entrySet()) {
                    int year = entry.getKey();
                    int rank = entry.getValue();
                    
                    // Инвертируем для отображения (чем выше столбец, тем популярнее)
                    int popularity = maxRank - rank + 1;
                    int barLength = (int) ((popularity / (double) maxRank) * 50);
                    
                    StringBuilder bar = new StringBuilder();
                    for (int i = 0; i < barLength; i++) {
                        bar.append("█");
                    }
                    
                    System.out.printf("  %d: %s #%d%n", year, bar.toString(), rank);
                }
            }
            
            // Экспорт данных
            System.out.print("\n💾 Экспортировать данные в файл? (Y/N): ");
            String exportChoice = scanner.nextLine().trim().toUpperCase();
            
            if (exportChoice.equals("Y")) {
                String exportFilename = targetName + "_analysis.txt";
                try (PrintWriter writer = new PrintWriter(exportFilename, "UTF-8")) {
                    writer.println("АНАЛИЗ ИМЕНИ: " + targetName);
                    writer.println("=".repeat(50));
                    writer.println();
                    writer.println("Найдено в " + foundInYears + " годах");
                    writer.println("Лучший ранг: #" + results.bestRank + " в " + results.bestYear);
                    writer.println("Худший ранг: #" + results.worstRank + " в " + results.worstYear);
                    writer.printf("Средний ранг: #%.3f%n", avgRank);
                    writer.println();
                    writer.println("Таблица по годам:");
                    writer.println("Год    | Ранг");
                    writer.println("-".repeat(15));
                    
                    for (Map.Entry<Integer, Integer> entry : results.allRanks.entrySet()) {
                        writer.printf("%-6d | #%d%n", entry.getKey(), entry.getValue());
                    }
                    
                    System.out.println("✅ Данные экспортированы в файл: " + exportFilename);
                } catch (IOException e) {
                    System.out.println("❌ Ошибка при экспорте данных: " + e.getMessage());
                }
            }
            
        } else {
            System.out.println("\n❌ Имя '" + targetName + "' не найдено ни в одном файле.");
            System.out.println("Возможные причины:");
            System.out.println("1. Имя написано с ошибкой");
            System.out.println("2. Имя не входит в популярные имена");
            System.out.println("3. Указан неверный пол");
        }
        
        printSeparator(60);
        System.out.println("✅ АНАЛИЗ ЗАВЕРШЕН!");
        printSeparator(60);
    }
    
    private static void printSeparator(int length) {
        System.out.println("=".repeat(length));
    }
}
