@echo off
echo 正在安装必要的Python包...
pip install tkinter pillow pyinstaller

echo 正在构建FiveM连接器EXE文件...
pyinstaller --onefile --windowed --name "VirtualCityRP連接器" --add-data "*.png;." fivem_connector.py

echo.
echo ============================================
echo 构建完成！
echo EXE文件位于: dist\VirtualCityRP連接器.exe
echo ============================================
echo.
pause