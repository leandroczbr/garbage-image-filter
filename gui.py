import dearpygui.dearpygui as dpg

values = None

richFolderEnabled = False

def printVodc():
    leftRichQuantity = 0
    rightRichQuantity = 0
    leftGarbageQuantity = 0
    rightGarbageQuantity = 0

    for vodc in values["richVodc"]:
        if vodc < dpg.get_value("vodcInputValue"):
            leftRichQuantity += 1
        else:
            rightRichQuantity += 1
    for vodc in values["garbageVodc"]:
        if vodc < dpg.get_value("vodcInputValue"):
            leftGarbageQuantity += 1
        else:
            rightGarbageQuantity += 1

    dpg.set_value("richVodcLess", str(leftRichQuantity / len(values["richVodc"])*100) + "% of rich images have vodc less than " + str(dpg.get_value("vodcInputValue")))
    dpg.set_value("garbageVodcMore", str(rightGarbageQuantity / len(values["garbageVodc"])*100) + "% of garbage images have vodc greater than or equal to " + str(dpg.get_value("vodcInputValue")))

def printCQ():
    leftRichQuantity = 0
    rightRichQuantity = 0
    leftGarbageQuantity = 0
    rightGarbageQuantity = 0

    for cq in values["richCQ"]:
        if cq < dpg.get_value("cqInputValue"):
            leftRichQuantity += 1
        else:
            rightRichQuantity += 1
    for cq in values["garbageCQ"]:
        if cq < dpg.get_value("cqInputValue"):
            leftGarbageQuantity += 1
        else:
            rightGarbageQuantity += 1

    dpg.set_value("garbageCQLess", str(leftGarbageQuantity / len(values["garbageCQ"])*100) + "% of garbage images have cq lower than " + str(dpg.get_value("cqInputValue")))
    dpg.set_value("richCQMore", str(rightRichQuantity / len(values["richCQ"])*100) + "% of rich images have cq greater than or equal to " + str(dpg.get_value("cqInputValue")))

def printBrightness():
    InsideRichQuantity = 0
    OutsideRichQuantity = 0
    InsideGarbageQuantity = 0
    OutsideGarbageQuantity = 0

    for b in values["richBrightness"]:
        if b >= dpg.get_value("bMinInputValue") and b < dpg.get_value("bMaxInputValue"):
            InsideRichQuantity += 1
        else:
            OutsideRichQuantity += 1
    for b in values["garbageBrightness"]:
        if b >= dpg.get_value("bMinInputValue") and b < dpg.get_value("bMaxInputValue"):
            InsideGarbageQuantity += 1
        else:
            OutsideGarbageQuantity += 1

    dpg.set_value("richBrightnessInside", str(InsideRichQuantity / len(values["richBrightness"])*100) + "% of rich images have brightness inside the range")
    dpg.set_value("garbageBrightnessOutside", str(OutsideGarbageQuantity / len(values["garbageBrightness"])*100) + "% of garbage images have brightness outside the range")

def vodcLineWrap(sender, app_data):
    dpg.set_value("vodcInputValue", dpg.get_value(sender))
    if (values["richVodc"] != 0): printVodc()
def cqLineWrap(sender, app_data):
    dpg.set_value("cqInputValue", dpg.get_value(sender))
    if (values["richCQ"] != 0): printCQ()
def bMinLineWrap(sender, app_data):
    dpg.set_value("bMinInputValue", dpg.get_value(sender))
    printBrightness()
def bMaxLineWrap(sender, app_data):
    dpg.set_value("bMaxInputValue", dpg.get_value(sender))
    printBrightness()


def filterRadioCallback(sender, app_data):
    ##Callback for the filtering-tab radio controlling rich-folder behavior.

    global richFolderEnabled
    if dpg.get_value(sender) == "Move to the rich folder":
        richFolderEnabled = True
        dpg.show_item("filterRichPathInputButton")
    elif dpg.get_value(sender) == "Stay on the folder":
        richFolderEnabled = False
        dpg.hide_item("filterRichPathInputButton")

def footer():
    dpg.set_item_pos("testProgress", (8, dpg.get_viewport_height()-66))
    dpg.set_item_height("childWindow", dpg.get_viewport_height()-173)

def createFileDialog(label, tag, parent, callback):
    def wrap(sender, app_data):
        callback(tag+"Value", sender, app_data)

    dpg.add_file_dialog(show = False, label=label, tag=tag, modal=True, directory_selector=True, file_count=1, callback=wrap)
    with dpg.group(horizontal=True, parent=parent):
        dpg.add_button(label=label, tag=tag+"Button", callback=lambda: dpg.show_item(tag))
        dpg.add_text("", source=tag+"Value")

def gui(dpg, callbacks, mainValues):

    dpg.create_context()

    with dpg.value_registry():
        dpg.add_float_value(label="Vodc threshold", default_value=5.128136422506532, tag="vodcInputValue")
        dpg.add_float_value(label="CQ threshold", default_value=7868.537667496424, tag="cqInputValue")
        dpg.add_float_value(label="Brightness min threshold", default_value=59.208974070485795, tag="bMinInputValue")
        dpg.add_float_value(label="Brightness max threshold", default_value=166.91254765898483, tag="bMaxInputValue")

        dpg.add_string_value(label="Test rich path", default_value="rich", tag="testRichPathInputValue")
        dpg.add_string_value(label="Test garbage path", default_value="garbage", tag="testGarbagePathInputValue")
        dpg.add_string_value(label="Filter matrix path", default_value="C:\\Users\\Leandro\\Pictures", tag="filterMatrixPathInputValue")
        dpg.add_string_value(label="Filter rich path", default_value="", tag="filterRichPathInputValue")
        dpg.add_string_value(label="Filter garbage path", default_value="C:\\Users\\Leandro\\Pictures\\evropa\\garbage", tag="filterGarbagePathInputValue")
        dpg.add_string_value(label="Filter analysis path", default_value="C:\\Users\\Leandro\\Pictures\\evropa\\analysis", tag="filterAnalysisPathInputValue")

    global values
    values = mainValues
    
    window = dpg.window(label="Tutorial", tag="window", no_scrollbar=True, no_scroll_with_mouse=True)
    window.__enter__()

    try:
        with dpg.tab_bar():
            with dpg.tab(label="Testing"):

                dpg.add_input_float(tag = "vodcInput", width=150,label="Variance of dominant color values higher than this will be considered garbage", source="vodcInputValue")
                dpg.add_input_float(tag = "cqInput", width=150, label="Color quantity values lower than this will be considered garbage", source="cqInputValue")

                with dpg.group(horizontal=True):
                    dpg.add_text("Brightness values beyond")
                    brightnessMinInput = dpg.add_input_float(tag = "bMinInput", width=150, label="and", source="bMinInputValue")
                    brightnessMaxInput = dpg.add_input_float(tag = "bMaxInput", width=150, label="will be considered garbage", source="bMaxInputValue")
                
                dpg.add_child_window(autosize_x=True, tag="childWindow")
    
                createFileDialog("Rich images path", "testRichPathInput", "childWindow", callbacks["fileCallback"])
                createFileDialog("Garbage images path", "testGarbagePathInput", "childWindow", callbacks["fileCallback"])

                dpg.add_input_int(label="Number of images to analyze (-1 for all)", default_value=-1, tag="testQuantity", parent="childWindow")
                dpg.add_button(label="Import images", callback= callbacks["importCallback"], parent="childWindow")

                with dpg.plot(label="Vodc", height=400, width=-1, tag="plot1", parent="childWindow"):
                    # optionally create legend
                    dpg.add_plot_legend()

                    # REQUIRED: create x and y axes
                    dpg.add_plot_axis(dpg.mvXAxis, label="x")
                    dpg.add_plot_axis(dpg.mvYAxis, label="y", tag="y_axis")

                    dpg.add_drag_line(label="dline1", parent="plot1", default_value= dpg.get_value("vodcInputValue"), callback=vodcLineWrap, color=[255, 255, 0, 255])

                    dpg.add_line_series([], [], label="richfrequency", parent="y_axis", tag="y_axis rich")
                    dpg.add_line_series([], [], label="garbagefrequency", parent="y_axis", tag="y_axis garbage")
            
                dpg.add_text("", tag="richVodcLess", parent="childWindow")
                dpg.add_text("", tag="garbageVodcMore", parent="childWindow")

                with dpg.plot(label="CQ", height=400, width=-1, tag="plot2", parent="childWindow"):
                    # optionally create legend
                    dpg.add_plot_legend()

                    # REQUIRED: create x and y axes
                    dpg.add_plot_axis(dpg.mvXAxis, label="x", tag="x_axis2")
                    dpg.add_plot_axis(dpg.mvYAxis, label="y", tag="y_axis2")

                    dpg.add_drag_line(label="dline2", parent="plot2", default_value= dpg.get_value("cqInputValue"), callback=cqLineWrap, color=[255, 255, 0, 255])
                    dpg.add_line_series([], [], label="richfrequency", parent="y_axis2", tag="y_axis2 rich")
                    dpg.add_line_series([], [], label="garbagefrequency", parent="y_axis2", tag="y_axis2 garbage")

                dpg.add_text("", tag="richCQMore", parent="childWindow")
                dpg.add_text("", tag="garbageCQLess", parent="childWindow")

                with dpg.plot(label="Brightness", height=400, width=-1, tag="plot3", parent="childWindow"):
                    # optionally create legend
                    dpg.add_plot_legend()

                    # REQUIRED: create x and y axes
                    dpg.add_plot_axis(dpg.mvXAxis, label="x", tag="x_axis3")
                    dpg.add_plot_axis(dpg.mvYAxis, label="y", tag="y_axis3")

                    dpg.add_drag_line(label="dline3a", parent="plot3", default_value= dpg.get_value("bMinInputValue"), callback=bMinLineWrap, color=[255, 255, 0, 255])
                    dpg.add_drag_line(label="dline3b", parent="plot3", default_value= dpg.get_value("bMaxInputValue"), callback=bMaxLineWrap, color=[255, 255, 0, 255])
                    
                    dpg.add_line_series([], [], label="richfrequency", parent="y_axis3", tag="y_axis3 rich")
                    dpg.add_line_series([], [], label="garbagefrequency", parent="y_axis3", tag="y_axis3 garbage")

                dpg.add_text("", tag="richBrightnessInside", parent="childWindow")
                dpg.add_text("", tag="garbageBrightnessOutside", parent="childWindow")

                add_button = dpg.add_button(label="Run analysis", callback= callbacks["testCallback"], parent="childWindow")

                with dpg.table(resizable=True,header_row=True, row_background=True, borders_innerH=True, borders_outerH=True, borders_innerV=True, borders_outerV=True, parent="childWindow"):

                    # use add_table_column to add columns to the table,
                    # table columns use child slot 0
                    dpg.add_table_column(label="Vodc Category", width_fixed=True)
                    dpg.add_table_column(label="Cq Category", width_fixed=True)
                    dpg.add_table_column(label="Brightness Category", width_fixed=True)
                    dpg.add_table_column(label="Rich", width_fixed=True)
                    dpg.add_table_column(label="Garbage", width_fixed=True)
                    dpg.add_table_column(label="Results", width_fixed=True)
                    dpg.add_table_column(label="Filter", width_fixed=True)

                    # add_table_next_column will jump to the next row
                    # once it reaches the end of the columns
                    # table next column use slot 1
                    for i in range(0, 8):
                        with dpg.table_row():
                            for j in range(3):
                                dpg.add_text(f"{(i//(2**j)%2)==1}")
                            dpg.add_button(label = f"r{i%2}/{i//2%2}/{i//4%2}",tag = f"r{i%2}/{i//2%2}/{i//4%2}", callback=callbacks["tableButtonCallback"])
                            dpg.add_button(label = f"g{i%2}/{i//2%2}/{i//4%2}",tag = f"g{i%2}/{i//2%2}/{i//4%2}", callback=callbacks["tableButtonCallback"])
                            dpg.add_text("%",tag=f"percentage {i%2}/{i//2%2}/{i//4%2}")
                            dpg.add_radio_button(items=["rich", "analysis", "garbage"], tag=f"radio {i%2}/{i//2%2}/{i//4%2}", horizontal=True, callback=callbacks["updateSettings"])

                    dpg.add_text(label="", tag="configuration", parent="childWindow")
                dpg.add_progress_bar(label="Progress", default_value=0, tag="testProgress", width=-1)
            with dpg.tab(label="Filtering", tag="filterTab"):
                # Use module-level callback defined above

                dpg.add_input_text(label="", tag="lastCheck", height=100, multiline=True, readonly=True)
                createFileDialog("Matrix folder path", "filterMatrixPathInput", "filterTab", callbacks["fileCallback"])
                dpg.add_text("What to do with rich images?")
                radioItens = ["Stay on the folder", "Move to the rich folder"]
                dpg.add_radio_button(items=radioItens, label="What to do with rich images?", tag="filterRadio", callback=filterRadioCallback)

                createFileDialog("Rich folder path", "filterRichPathInput", "filterTab", callbacks["fileCallback"])
                dpg.hide_item("filterRichPathInputButton")
                createFileDialog("Garbage folder path", "filterGarbagePathInput", "filterTab", callbacks["fileCallback"])
                createFileDialog("Analysis folder path", "filterAnalysisPathInput", "filterTab", callbacks["fileCallback"])

                dpg.add_input_int(label="Number of images to filter (-1 for all)", default_value=-1, tag="filterQuantity")

                dpg.add_button(label="Run filter", callback= callbacks["filterCallback"])
                dpg.add_progress_bar(label="Progress", default_value=0, tag="filterProgress", width=-1)
                dpg.add_text(label="", tag="filterDebug")
    finally:
        window.__exit__(None, None, None)

    callbacks["updateSettings"](first=True)

    dpg.set_viewport_resize_callback(footer)
    dpg.create_viewport(title='Data analysis', width=800, height=600)
    dpg.setup_dearpygui()
    dpg.show_viewport()
    dpg.set_primary_window("window", True)
    dpg.start_dearpygui()
    dpg.destroy_context()
    
    print("GUI closed")

    return window