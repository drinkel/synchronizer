import sys
from pathlib import Path
import shutil
import os
import random
import time
import logging
import hashlib

def main():
    if len(sys.argv) != 6:
        raise SystemExit("There must be 6 command line arguments.")
    
    args = [sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5]]

    if not os.path.isdir(args[0]):
        raise SystemExit("First agrument is not a directory.")
    
    if not os.path.isdir(args[1]):
        raise SystemExit("Second agrument is not a directory.")
    
    try:
        int(args[2])
    except ValueError:
        raise SystemExit("Third argument is not integer number.")
    
    if not os.path.exists(os.path.dirname(args[4])):
        raise SystemExit("Directory for log file doesn't exist.")
    
    logging.basicConfig(
        handlers=(logging.FileHandler(str(sys.argv[5])), logging.StreamHandler()),
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )

    def file_hash(file_path):
        hashfunc = hashlib.sha256()
        with open(file_path, 'rb') as file:
            while chunk := file.read(8192):
                hashfunc.update(chunk)
        return hashfunc.hexdigest()

    def rename(old_name, new_name, path_to_file_with_old_name):
        a = os.listdir(str(path_to_file_with_old_name))
        indexes = []

        for i in range(len(a)):
            if not os.path.isfile(os.path.join(path_to_file_with_old_name, a[i])):
                indexes.append(i)

        for i in sorted(indexes, reverse=True):
            a.pop(i)

        for i in range(len(a)):
            if new_name == a[i]:
                os.rename(os.path.join(path_to_file_with_old_name, a[i]), os.path.join(path_to_file_with_old_name, random.randint(100000, 1000000000000)))

        os.rename(os.path.join(path_to_file_with_old_name, old_name), os.path.join(path_to_file_with_old_name, new_name))

    sourcearr = []
    replacearr = []
    extrasource = []
    extrareplace = []

    #Создаю массив с путями ко всем файлам в папке source/replace
    #Create an array with paths to all files in the folder source/replace
    for root, dirs, files in os.walk(args[0]):
            for name in files:
                sourcearr.append(os.path.join(root, name))
                #extrasource.append(os.path.join(root, name))
                
    for root, dirs, files in os.walk(args[1]):
            for name in files:
                replacearr.append(os.path.join(root, name))

    #Сравниваю поэлементно
    #Compare element by element
    temp = replacearr
    for i in range(len(sourcearr)):
        for k in range(len(replacearr)):
            if file_hash(sourcearr[i]) == file_hash(replacearr[k]) and os.path.basename(sourcearr[i]) != os.path.basename(replacearr[k]):
                #Подгоняем имя
                #Modifying the filename
                logging.info(f"File was renamed from {str(replacearr[k])} to {str(os.path.join(os.path.dirname(replacearr[k]), os.path.basename(sourcearr[i])))}")
                os.rename(replacearr[k], os.path.join(os.path.dirname(replacearr[k]), os.path.basename(sourcearr[i])))
                #Чтобы не было ошибки при перемещении файла из директории в эту же директорию
                #To avoid errors when moving a file within the same directory
                if os.path.join(os.path.dirname(replacearr[k]), os.path.basename(sourcearr[i])) != os.path.join(args[1], os.path.basename(sourcearr[i])):
                    logging.info(f"File was moved from {os.path.join(os.path.dirname(replacearr[k]), os.path.basename(sourcearr[i]))} to {str(args[1])}")
                    shutil.move(os.path.join(os.path.dirname(replacearr[k]), os.path.basename(sourcearr[i])), str(args[1]))
                temp[k] = str(os.path.dirname(replacearr[k]) + "/" + os.path.basename(sourcearr[i]))

    for k in range(len(temp)):
        replacearr[k] = temp[k]

    #Массив с именами файлов без путей
    #Array of filenames without paths
    basesource = []
    for i in range(len(sourcearr)):
        basesource.append(os.path.basename(sourcearr[i]))

    #Удаляю файлы из replace которых нет в source
    #Deleting files from replace that are not present in source
    indexestoremove = []
    temporaryarr = []

    for root, dirs, files in os.walk(args[1]):
            for name in files:
                temporaryarr.append(os.path.join(root, name))

    reversedreplace = list(reversed(temporaryarr))

    for i in range(len(reversedreplace)):
        if os.path.basename(reversedreplace[i]) in basesource:
            indexestoremove.append(i)
            basesource.remove(os.path.basename(reversedreplace[i]))

    for i in sorted(indexestoremove, reverse=True):
        reversedreplace.pop(i)

    for i in range(len(reversedreplace)):
        os.remove(reversedreplace[i])
        logging.info(f"File was removed: {str(reversedreplace[i])}")

    #Копирую файлы из source в replace которых нет в replace
    #Copying files from source to replace that do not exist in replace
    for i in range(len(sourcearr)):
        if os.path.basename(sourcearr[i]) in basesource:
            shutil.copy(str(sourcearr[i]), str(args[1]))
            logging.info(f"File was copied: {str(sourcearr[i])} to {str(args[1])}")

    #Удаляю пустые папки из replace
    #Deleting empty directories from replace
    paths = []
    for root, dirs, files in os.walk(args[1]):
        for dir_name in dirs:
            full_dir_path = os.path.join(root, dir_name)
            paths.append(full_dir_path)
        for file_name in files:
            full_file_path = os.path.join(root, file_name)
            paths.append(full_file_path)

    sorted_paths = sorted(paths, key=lambda x: x.count('/'), reverse=True)

    for i in sorted_paths:
        try:
            os.rmdir(i)
            logging.info(f"Directory was removed: {i}")
        except OSError:
            continue
    
    #Воссоздаем структуру папок из source в replace
    #Creating the folder structure from source in replace
    for root, dirs, files in os.walk(args[0]):
        for dir_name in dirs:
            full_dir_path = os.path.join(root, dir_name)
            extrasource.append(full_dir_path)
        for file_name in files:
            full_file_path = os.path.join(root, file_name)
            extrasource.append(full_file_path)

    #Перемещаю файлы по местам
    #Relocating files
    for root, dirs, files in os.walk(args[1]):
        for name in files:
            extrareplace.append(os.path.join(root, name))

    for i in range(len(extrareplace)):
        for j in range(len(extrasource)):
            if os.path.isfile(extrareplace[i]) == True and os.path.basename(extrareplace[i]) == os.path.basename(extrasource[j]):
                t = extrasource[j].replace("/" + os.path.basename(extrasource[j]), '')
                t = t.replace(args[0], args[1])
                if not os.path.exists(t):
                    os.makedirs(t)
                    logging.info(f"Directory was created: {t}")
                if os.path.dirname(extrareplace[i]) != t:
                    shutil.move(extrareplace[i], t)
                    logging.info(f"File was moved from {extrareplace[i]} to {t}")
            else:
                t = extrasource[j].replace(args[0], args[1])
                if os.path.isdir(extrasource[j]) == True and os.path.basename(t) not in extrareplace:
                    try:
                        os.makedirs(t)
                        logging.info(f"Directories was created: {t}")
                    except FileExistsError:
                        continue

try:
    int(sys.argv[4])
except ValueError:
    raise SystemExit("Fourth argument is not integer number.")

for _ in range(int(sys.argv[4])):
    if __name__ == '__main__':
        main()
    time.sleep(int(sys.argv[3]))