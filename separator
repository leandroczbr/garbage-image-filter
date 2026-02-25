"""
separator
---------
Image filtering utilities used by the GUI. This module provides routines to
import images from disk, extract simple statistics (variance of dominant
color ratios, unique color counts, and average brightness), build a 3D
classification matrix (vodc / cq / brightness) and move files to target
folders based on filter decisions.

Only non-obvious behavior is documented: how vodc is computed, how binning
into classes works, and how the GUI-driven thresholds are used.
"""

import math
import os
import random
from PIL import Image
import dearpygui.dearpygui as dpg
import gui

richImages = []
garbageImages = []

# Number of histogram bins used when plotting frequency distributions.
classSize = 200

# Matrices used by the test UI (placeholders will be filled with image lists)
richMatrix = [[[[0 for x in range(2)] for x in range(2)] for x in range(2)] for x in range(2)]
garbageMatrix = [[[[0 for x in range(2)] for x in range(2)] for x in range(2)] for x in range(2)]

# Default mapping from 3-bit category keys to actions shown in the GUI.
# Keys are strings 'vodc/cq/brightness' where each digit is 0/1 for the bucket.
filterSettings = {
    "0/0/0": "rich",
    "1/0/0": "analysis",
    "0/1/0": "analysis",
    "1/1/0": "analysis",
    "0/0/1": "garbage",
    "1/0/1": "garbage",
    "0/1/1": "garbage",
    "1/1/1": "garbage",
}

# Cached summary statistics used by the UI
values = {
    "richVodc": 0,
    "richCQ": 0,
    "richBrightness": 0,
    "garbageVodc": 0,
    "garbageCQ": 0,
    "garbageBrightness": 0
}

def moveFile(src, dst):
    """Move a file from `src` to `dst`.

    Uses `os.rename` and prints an error message on failure. The GUI uses
    this to relocate classified images into target folders.
    """
    print(f"Moving file from {src} to {dst}...")
    try:
        os.rename(src, dst)
    except Exception as e:
        print(f"Error moving file from {src} to {dst}: {e}")

def fileCallback(tag, sender, app_data):
    ##DearPyGui file selection callback.
    dpg.set_value(tag, app_data['file_path_name'])

def updateSettings(*,first = False):
    if (first == False):
        for i in range(2):
            for j in range(2):
                for k in range(2):
                    filterSettings[f"{i}/{j}/{k}"] = dpg.get_value(f"radio {i}/{j}/{k}")
    dpg.set_value("lastCheck", "Last check: \n" + "".join([f"{key}: {value} \n" for key, value in filterSettings.items()]))
    ##Update `filterSettings` from the radio widgets in the GUI.

def tableButtonCallback(sender, app_data):
    if sender[0] == "r":
        random.choice(richMatrix[int(sender[1])][int(sender[3])][int(sender[5])]).show()
    else:
        random.choice(garbageMatrix[int(sender[1])][int(sender[3])][int(sender[5])]).show()

def testCallback(sender, app_data):
    """Build filter matrices for the 'test' UI and choose default actions.

    Reads previously computed summary `values` and populates the
    `richMatrix` and `garbageMatrix` using `getFilterMatrix`. Then for each
    3D cell it compares counts and decides whether the cell is predominantly
    'rich' or 'garbage'. If one class contains >=75% of the images in that
    cell the radio option is set to that class; otherwise the widget is
    set to 'analysis'. The percentage label is updated accordingly.

    Early-return if statistics haven't been computed yet.
    """
    if values["richVodc"] == 0 or  values["garbageVodc"] == 0:
        return
    global richMatrix
    global garbageMatrix

    richMatrix = getFilterMatrix(richImages, values["richVodc"], values["richCQ"], values["richBrightness"], "testProgress", 0.0, 0.5, "r")
    garbageMatrix = getFilterMatrix(garbageImages, values["garbageVodc"], values["garbageCQ"], values["garbageBrightness"], "testProgress", 0.5, 1.0, "g")

    for i in range(2):
        for j in range(2):
            for k in range(2):
                if len(richMatrix[i][j][k]) - len(garbageMatrix[i][j][k]) == 0:
                    dpg.set_value(f"percentage {i}/{j}/{k}", "Neither")
                    dpg.set_value(f"radio {i}/{j}/{k}", "analysis")
                else:
                    isRicher = math.copysign(1, len(richMatrix[i][j][k]) - len(garbageMatrix[i][j][k]))
                    percentage = (len(richMatrix[i][j][k]) if isRicher == 1 else len(garbageMatrix[i][j][k])) / (len(richMatrix[i][j][k]) + len(garbageMatrix[i][j][k])) * 100 
                    dpg.set_value(f"percentage {i}/{j}/{k}", f"{percentage:.2f}% {'rich' if isRicher == 1 else 'garbage'}") 
                    if percentage >= 75:
                        dpg.set_value(f"radio {i}/{j}/{k}", "rich" if isRicher == 1 else "garbage")
                    else:
                        dpg.set_value(f"radio {i}/{j}/{k}", "analysis")
    updateSettings()

def extractInformation(images, progressTag, pStart, pEnd, label = None):
    vodc = [] ## variance of dominant color distance to the next dominant color
    cq = [] ## unique color quantity of the images
    brightness = []; ## average brightness of the images
    for imageIndex in range(len(images)):
        print("Extracting image " + images[imageIndex][1] + " of " + str(len(images)) + " for label " + label)
        dpg.set_value(progressTag, pStart + (pEnd - pStart) * imageIndex / len(images))
        
        dominant = images[imageIndex][0].getcolors(500000)
        
        if dominant is None:
            cq.append(500000)
            vodc.append(1)
            brightness.append(127.5)
        elif len(dominant) == 1:
            cq.append(1)
            vodc.append(1)
            brightness.append((dominant[0][1][0] + dominant[0][1][1] + dominant[0][1][2]) / 3)
        else:
            cq.append(len(dominant))
            ## sort the dominant colors in descending order of their count
            dominant = sorted(dominant, key = lambda x: x[0], reverse = True)
            ## add the variance to the vodc
            # Compute vodc as the maximum ratio of consecutive dominant
            # color counts among the top colors (up to 10 comparisons). A
            # higher ratio means the most dominant color is much more
            # frequent than the next one.
            vodc.append(max(dominant[x][0] / dominant[x+1][0]
                            for x in range(min(len(dominant) - 1, 10))))

            # Compute a brightness weighted by color count. `dominant` may
            # contain either RGB tuples or grayscale numbers depending on the
            # image mode; handle both cases.
            bSum = 0
            for (count, color) in dominant:
                if type(color) == tuple:
                    bSum += sum(color) / len(color) * count
                else:
                    bSum += color * count
            brightness.append(bSum / (images[imageIndex][0].size[0] * images[imageIndex][0].size[1]))

    return [vodc, cq, brightness]

def plotFrequency(raw1, raw2, label1 , label2, parent):
    """Bin two raw distributions into `classSize` buckets and update plots.

    `raw1` and `raw2` are lists of numeric values (e.g. vodc or brightness).
    We compute the min/max across both lists, split the range into
    `classSize` equal-width bins, and compute normalized frequencies for
    each input. The GUI expects plot data as [x_values, y_values], and the
    function writes scaled frequency curves back into the DearPyGui items
    identified by `parent + ' ' + label1/label2`.
    """
    maxRaw = max(raw1 + raw2)
    minRaw = min(raw1 + raw2)
    step = (maxRaw - minRaw) / classSize
    plotX = [minRaw + x * step for x in range(classSize)]
    frequency1 = [0] * classSize
    frequency2 = [0] * classSize

    # Assign each value to a bin. The `not (...)` expression ensures the
    # max edge is inclusive for the last bin while preserving half-open
    # intervals for intermediate bins.
    for index in range(classSize):
        lower = minRaw + (step * index)
        upper = minRaw + (step * (index + 1))
        for v in raw1:
            if v >= lower and not (v > upper and index < classSize - 1):
                frequency1[index] += 1
        for v in raw2:
            if v >= lower and not (v > upper and index < classSize - 1):
                frequency2[index] += 1

    frequency1 = [f / len(raw1) for f in frequency1]
    frequency2 = [f / len(raw2) for f in frequency2]

    dpg.set_value(parent + " " + label1, [plotX, [f * classSize for f in frequency1]])
    dpg.set_value(parent + " " + label2, [plotX, [f * classSize for f in frequency2]])

    return [plotX, frequency1, frequency2]

def importImagesFromFolder(folderPath, quantity, progressTag, pStart, pEnd):
    ##Load up to `quantity` images from `folderPath`.

    Images = []

    dirList = [x for x in os.listdir(folderPath) if x.endswith(".jpg") or x.endswith(".png")]
    dirList = dirList[:min(quantity, len(dirList))] if quantity != -1 else dirList

    for index in range(len(dirList)):
        dpg.set_value(progressTag, pStart + (pEnd - pStart) * index / len(dirList))

        path = folderPath + '\\' + dirList[index]
        try:
            openedImage = Image.open(path)
            openedImage.load()
            Images.append([openedImage, path])
        except Exception as e:
            print(f"Error loading image {path}: {e}")

    return Images

def importCallback(sender, app_data):
    global richImages, garbageImages

    richImages = importImagesFromFolder(dpg.get_value("testRichPathInputValue"), dpg.get_value("testQuantity"), "testProgress", 0.0, 0.5)
    garbageImages = importImagesFromFolder(dpg.get_value("testGarbagePathInputValue"), dpg.get_value("testQuantity"), "testProgress", 0.5, 1.0)

    # Extract statistics for both sets and store them in the `values` cache
    values["richVodc"], values["richCQ"], values["richBrightness"] = extractInformation(richImages, "testProgress", 0.1, 0.55, "rich")
    values["garbageVodc"], values["garbageCQ"], values["garbageBrightness"] = extractInformation(garbageImages, "testProgress", 0.55, 1.0, "garbage")

    global X, richY, garbageY
    [X, richY, garbageY] = plotFrequency(values["richVodc"], values["garbageVodc"], label1="rich", label2="garbage", parent="y_axis")
    global X2, richY2, garbageY2
    [X2, richY2, garbageY2] = plotFrequency(values["richCQ"], values["garbageCQ"], label1="rich", label2="garbage", parent="y_axis2")
    global X3, richY3, garbageY3
    [X3, richY3, garbageY3] = plotFrequency(values["richBrightness"], values["garbageBrightness"], label1="rich", label2="garbage", parent="y_axis3") 

    gui.printVodc()
    gui.printCQ()
    gui.printBrightness()

    dpg.set_value("testProgress", -1.0)

def getFilterMatrix(images, vodcL, cqL, brightnessL, progressTag, pStart, pEnd, tag = None):    
    ##Create a 3D classification matrix for the provided images.

    # 3D matrix where the dimensions are vodc, cq and brightness and the values are lists of images
    matrix = [[[[] for x in range(2)] for x in range(2)] for x in range(2)]

    for index in range(len(cqL)):
        dpg.set_value(progressTag, pStart + (pEnd - pStart) * index / len(cqL))

        cq = cqL[index]
        vodc = vodcL[index]
        b = brightnessL[index]

        # Determine bucket indices using GUI threshold widgets
        vodcCategory = 0 if vodc <= dpg.get_value("vodcInputValue") else 1
        cqCategory = 0 if cq >= dpg.get_value("cqInputValue") else 1
        brightnessCategory = 0 if dpg.get_value("bMinInputValue") <= b <= dpg.get_value("bMaxInputValue") else 1

        matrix[vodcCategory][cqCategory][brightnessCategory].append(images[index])

    dpg.set_value(progressTag, 1.0)

    if tag:
        countMatrix = [[[len(matrix[i][j][k]) for k in range(2)] for j in range(2)] for i in range(2)]
        for i in range(2):
            for j in range(2):
                for k in range(2):
                    dpg.set_item_label(f"{tag}{i}/{j}/{k}", f"{countMatrix[i][j][k]}")

    return matrix

def filterCallback(sender, app_data):

    dpg.set_value("filterDebug", "Starting filtering process...")

    openedImages = importImagesFromFolder(dpg.get_value("filterMatrixPathInputValue"), dpg.get_value("filterQuantity"), "filterProgress", 0.0, 1.0)
    
    vodc, cq, brightness = extractInformation(openedImages, "filterProgress", 0, 1/3, "main")
    matrix = getFilterMatrix(openedImages, vodc, cq, brightness, progressTag= "filterProgress", pStart=1/3, pEnd=2/3)
    
    for i in range(2):
        for j in range(2):
            for k in range(2):
                print(f"here comes {filterSettings[f"{i}/{j}/{k}"]}")
                if filterSettings[f"{i}/{j}/{k}"] == "rich":
                    for image in matrix[i][j][k]:
                        if gui.richFolderEnabled:
                            moveFile(image[1], dpg.get_value("filterRichPathInputValue") + '\\' + os.path.basename(image[1]))
                        else:
                            print(f"Image {image[1]} stays!")
                elif filterSettings[f"{i}/{j}/{k}"] == "garbage":
                    for image in matrix[i][j][k]:
                        moveFile(image[1], dpg.get_value("filterGarbagePathInputValue") + '\\' + os.path.basename(image[1]))
                elif filterSettings[f"{i}/{j}/{k}"] == "analysis":
                    for image in matrix[i][j][k]:
                        moveFile(image[1], dpg.get_value("filterAnalysisPathInputValue") + '\\' + os.path.basename(image[1]))
        
gui.gui(dpg, {
    "importCallback": importCallback,
    "filterCallback": filterCallback,
    "testCallback": testCallback,
    "tableButtonCallback": tableButtonCallback,
    "updateSettings": updateSettings,
    "fileCallback": fileCallback
},values)