#include <iostream>
#include <fstream>
#include <string>
#include <vector>
#include <algorithm>
#include <ctime>
#include <direct.h>
#include <windows.h>

using namespace std;

string INPUT_FILE = "data.csv";
string OUTPUT_FILE = "sorted.txt";
string TEMP_FOLDER = "temp_chunks_cpp";
int MAX_ROWS = 1000000;
int SORT_COLUMN = 0;
bool REVERSE = false;

string getCol(string line, int col) {
    int cur = 0;
    int start = 0;
    string result = "";
    
    for (int i = 0; i < line.length(); i++) {
        if (line[i] == ',') {
            if (cur == col) {
                result = line.substr(start, i - start);
                return result;
            }
            cur = cur + 1;
            start = i + 1;
        }
    }
    
    if (cur == col) {
        result = line.substr(start);
    }
    
    return result;
}

bool comp(string a, string b) {
    string keyA = getCol(a, SORT_COLUMN);
    string keyB = getCol(b, SORT_COLUMN);
    
    bool result;
    
    if (SORT_COLUMN == 0 || SORT_COLUMN == 6 || SORT_COLUMN == 7) {
        double numA = atof(keyA.c_str());
        double numB = atof(keyB.c_str());
        result = numA < numB;
    }
    else {
        result = keyA < keyB;
    }
    
    // Если обратный порядок — инвертируем
    if (REVERSE) {
        return !result;
    }
    return result;
}

void makeFolder(string path) {
    _mkdir(path.c_str());
}

void removeFolder(string path) {
    string cmd = "rmdir /s /q \"" + path + "\"";
    system(cmd.c_str());
}

double now() {
    return (double)clock() / CLOCKS_PER_SEC;
}

int main(int argc, char* argv[]) {
    SetConsoleCP(65001);
    SetConsoleOutputCP(65001);
    setlocale(LC_ALL, ".UTF8");
    
    // Разбор аргументов командной строки
    if (argc > 1) {
        SORT_COLUMN = atoi(argv[1]) - 1;
    }
    else {
        cout << "По какой колонке сортируем?" << endl;
        cout << "1 - flight_id" << endl;
        cout << "2 - airline" << endl;
        cout << "3 - flight_number" << endl;
        cout << "4 - departure_city" << endl;
        cout << "5 - arrival_city" << endl;
        cout << "6 - departure_time" << endl;
        cout << "7 - duration_min" << endl;
        cout << "8 - ticket_price" << endl;
        cout << "Введи номер (1-8): ";
        
        int choice;
        cin >> choice;
        SORT_COLUMN = choice - 1;
    }
    
    // Проверка на обратный порядок
    if (argc > 2) {
        string arg2 = argv[2];
        if (arg2 == "--reverse") {
            REVERSE = true;
        }
    }
    
    cout << endl;
    cout << "========================================" << endl;
    cout << "ЭТАП 1: РАЗБИЕНИЕ НА КУСКИ" << endl;
    if (REVERSE) {
        cout << "  (сортировка по убыванию)" << endl;
    }
    cout << "========================================" << endl;
    
    double startTime = now();
    
    makeFolder(TEMP_FOLDER);
    
    ifstream bigFile;
    bigFile.open(INPUT_FILE);
    
    if (!bigFile.is_open()) {
        cout << "Ошибка! Не могу открыть файл " << INPUT_FILE << endl;
        system("pause");
        return 1;
    }
    
    string header;
    getline(bigFile, header);
    
    vector<string> tempFiles;
    vector<string> buffer;
    
    int totalRows = 0;
    int chunkNum = 0;
    
    string line;
    while (getline(bigFile, line)) {
        buffer.push_back(line);
        totalRows = totalRows + 1;
        
        if (buffer.size() >= MAX_ROWS) {
            chunkNum = chunkNum + 1;
            
            sort(buffer.begin(), buffer.end(), comp);
            
            string fname = TEMP_FOLDER + "/chunk_" + to_string(chunkNum) + ".csv";
            
            ofstream tempFile;
            tempFile.open(fname);
            
            for (int i = 0; i < buffer.size(); i++) {
                tempFile << buffer[i] << "\n";
            }
            
            tempFile.close();
            tempFiles.push_back(fname);
            buffer.clear();
            
            cout << "  Кусок " << chunkNum << " готов | Всего строк: " << totalRows << " | Прошло секунд: " << (int)(now() - startTime) << endl;
        }
    }
    
    if (buffer.size() > 0) {
        chunkNum = chunkNum + 1;
        
        sort(buffer.begin(), buffer.end(), comp);
        
        string fname = TEMP_FOLDER + "/chunk_" + to_string(chunkNum) + ".csv";
        
        ofstream tempFile;
        tempFile.open(fname);
        
        for (int i = 0; i < buffer.size(); i++) {
            tempFile << buffer[i] << "\n";
        }
        
        tempFile.close();
        tempFiles.push_back(fname);
        buffer.clear();
    }
    
    bigFile.close();
    
    double splitTime = now();
    
    cout << endl;
    cout << "Разбиение закончено!" << endl;
    cout << "  Количество кусков: " << chunkNum << endl;
    cout << "  Всего строк: " << totalRows << endl;
    cout << "  Время: " << (int)(splitTime - startTime) << " секунд" << endl;
    
    cout << endl;
    cout << "========================================" << endl;
    cout << "ЭТАП 2: СЛИЯНИЕ КУСКОВ" << endl;
    if (REVERSE) {
        cout << "  (по убыванию — ищем максимум)" << endl;
    }
    cout << "========================================" << endl;
    
    vector<ifstream> openedFiles;
    for (int i = 0; i < tempFiles.size(); i++) {
        ifstream f;
        f.open(tempFiles[i]);
        openedFiles.push_back(move(f));
    }
    
    vector<string> curKeys;
    vector<string> curLines;
    vector<int> curIdx;
    
    for (int i = 0; i < openedFiles.size(); i++) {
        string line;
        if (getline(openedFiles[i], line)) {
            string key = getCol(line, SORT_COLUMN);
            curKeys.push_back(key);
            curLines.push_back(line);
            curIdx.push_back(i);
        }
    }
    
    ofstream outFile;
    outFile.open(OUTPUT_FILE);
    outFile << header << "\n";
    
    int written = 0;
    double lastTime = now();
    
    while (curKeys.size() > 0) {
        int bestPos = 0;
        
        if (SORT_COLUMN == 0 || SORT_COLUMN == 6 || SORT_COLUMN == 7) {
            double bestVal = atof(curKeys[0].c_str());
            
            for (int i = 1; i < curKeys.size(); i++) {
                double val = atof(curKeys[i].c_str());
                
                if (REVERSE) {
                    // По убыванию — ищем максимум
                    if (val > bestVal) {
                        bestVal = val;
                        bestPos = i;
                    }
                }
                else {
                    // По возрастанию — ищем минимум
                    if (val < bestVal) {
                        bestVal = val;
                        bestPos = i;
                    }
                }
            }
        }
        else {
            string bestVal = curKeys[0];
            
            for (int i = 1; i < curKeys.size(); i++) {
                if (REVERSE) {
                    // По убыванию — ищем максимум
                    if (curKeys[i] > bestVal) {
                        bestVal = curKeys[i];
                        bestPos = i;
                    }
                }
                else {
                    // По возрастанию — ищем минимум
                    if (curKeys[i] < bestVal) {
                        bestVal = curKeys[i];
                        bestPos = i;
                    }
                }
            }
        }
        
        outFile << curLines[bestPos] << "\n";
        written = written + 1;
        
        int fileIdx = curIdx[bestPos];
        string newLine;
        
        if (getline(openedFiles[fileIdx], newLine)) {
            string newKey = getCol(newLine, SORT_COLUMN);
            curKeys[bestPos] = newKey;
            curLines[bestPos] = newLine;
        }
        else {
            curKeys.erase(curKeys.begin() + bestPos);
            curLines.erase(curLines.begin() + bestPos);
            curIdx.erase(curIdx.begin() + bestPos);
        }
        
        double curTime = now();
        if (curTime - lastTime >= 5) {
            cout << "  Записано строк: " << written << " | Осталось файлов: " << curKeys.size() << " | Прошло секунд: " << (int)(curTime - splitTime) << endl;
            lastTime = curTime;
        }
    }
    
    outFile.close();
    
    for (int i = 0; i < openedFiles.size(); i++) {
        openedFiles[i].close();
    }
    
    double mergeTime = now();
    
    cout << endl;
    cout << "Слияние закончено!" << endl;
    cout << "  Записано строк: " << written << endl;
    cout << "  Время: " << (int)(mergeTime - splitTime) << " секунд" << endl;
    
    cout << endl;
    cout << "Удаляю временные файлы..." << endl;
    removeFolder(TEMP_FOLDER);
    cout << "Временные файлы удалены!" << endl;
    
    double totalTime = now() - startTime;
    
    cout << endl;
    cout << "========================================" << endl;
    cout << "ГОТОВО!" << endl;
    if (REVERSE) {
        cout << "  Порядок: по убыванию" << endl;
    }
    else {
        cout << "  Порядок: по возрастанию" << endl;
    }
    cout << "  Исходный файл: " << INPUT_FILE << endl;
    cout << "  Отсортированный файл: " << OUTPUT_FILE << endl;
    cout << "  Всего строк: " << totalRows << endl;
    cout << "  Время разбиения: " << (int)(splitTime - startTime) << " секунд" << endl;
    cout << "  Время слияния: " << (int)(mergeTime - splitTime) << " секунд" << endl;
    cout << "  Общее время: " << (int)totalTime << " секунд (" << totalTime/60.0 << " минут)" << endl;
    cout << "========================================" << endl;
    
    system("pause");
    return 0;
}