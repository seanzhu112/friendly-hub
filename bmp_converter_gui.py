import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from PIL import Image
import threading
import time


class BMPConverterGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("BMP文件批量转换工具")
        self.root.geometry("800x600")
        self.root.resizable(True, True)

        # 变量
        self.source_dir = tk.StringVar()
        self.target_format = tk.StringVar(value="PNG")
        self.delete_original = tk.BooleanVar(value=False)
        self.quality_var = tk.IntVar(value=95)
        self.is_processing = False

        self.setup_ui()

    def setup_ui(self):
        # 主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)

        # 标题
        title_label = ttk.Label(main_frame, text="BMP文件批量转换工具",
                                font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))

        # 源目录选择
        ttk.Label(main_frame, text="源目录:").grid(row=1, column=0, sticky=tk.W, pady=5)

        dir_frame = ttk.Frame(main_frame)
        dir_frame.grid(row=1, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        dir_frame.columnconfigure(0, weight=1)

        self.dir_entry = ttk.Entry(dir_frame, textvariable=self.source_dir)
        self.dir_entry.grid(row=0, column=0, sticky=(tk.W, tk.E))

        ttk.Button(dir_frame, text="浏览...",
                   command=self.browse_directory).grid(row=0, column=1, padx=(5, 0))

        # 目标格式选择
        ttk.Label(main_frame, text="目标格式:").grid(row=2, column=0, sticky=tk.W, pady=5)

        format_frame = ttk.Frame(main_frame)
        format_frame.grid(row=2, column=1, sticky=tk.W, pady=5)

        formats = [("PNG", "PNG"), ("JPEG", "JPEG"), ("TIFF", "TIFF"), ("WEBP", "WEBP")]
        for i, (text, value) in enumerate(formats):
            ttk.Radiobutton(format_frame, text=text, value=value,
                            variable=self.target_format).grid(row=0, column=i, padx=(0, 10))

        # 选项框架
        options_frame = ttk.Frame(main_frame)
        options_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)

        ttk.Checkbutton(options_frame, text="转换后删除原BMP文件",
                        variable=self.delete_original).grid(row=0, column=0, sticky=tk.W)

        # JPEG质量调节
        ttk.Label(options_frame, text="JPEG质量:").grid(row=0, column=1, sticky=tk.W, padx=(20, 5))

        self.quality_var = tk.IntVar(value=95)
        quality_scale = ttk.Scale(options_frame, from_=1, to=100,
                                  variable=self.quality_var, orient=tk.HORIZONTAL)
        quality_scale.grid(row=0, column=2, sticky=tk.W)

        self.quality_label = ttk.Label(options_frame, text="95")
        self.quality_label.grid(row=0, column=3, sticky=tk.W)

        # 绑定质量值变化事件
        def update_quality_label(*args):
            self.quality_label.config(text=str(self.quality_var.get()))

        self.quality_var.trace('w', update_quality_label)

        # 控制按钮
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=4, column=0, columnspan=3, pady=20)

        self.start_button = ttk.Button(button_frame, text="开始转换",
                                       command=self.start_conversion)
        self.start_button.grid(row=0, column=0, padx=(0, 10))

        ttk.Button(button_frame, text="模拟运行",
                   command=self.dry_run).grid(row=0, column=1, padx=(0, 10))

        ttk.Button(button_frame, text="清空日志",
                   command=self.clear_log).grid(row=0, column=2)

        # 进度条
        ttk.Label(main_frame, text="进度:").grid(row=5, column=0, sticky=tk.W, pady=(10, 5))

        self.progress = ttk.Progressbar(main_frame, mode='determinate')
        self.progress.grid(row=6, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))

        # 日志区域
        ttk.Label(main_frame, text="处理日志:").grid(row=7, column=0, sticky=tk.W, pady=(10, 5))

        log_frame = ttk.Frame(main_frame)
        log_frame.grid(row=8, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)

        self.log_text = tk.Text(log_frame, height=15, wrap=tk.WORD)
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        scrollbar = ttk.Scrollbar(log_frame, orient=tk.VERTICAL, command=self.log_text.yview)
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.log_text.config(yscrollcommand=scrollbar.set)

        # 状态栏
        self.status_var = tk.StringVar(value="就绪")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var,
                               relief=tk.SUNKEN, style='TLabel')
        status_bar.grid(row=9, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(5, 0))

    def browse_directory(self):
        directory = filedialog.askdirectory()
        if directory:
            self.source_dir.set(directory)

    def log_message(self, message):
        self.log_text.insert(tk.END, f"{time.strftime('%H:%M:%S')} - {message}\n")
        self.log_text.see(tk.END)
        self.root.update()

    def clear_log(self):
        self.log_text.delete(1.0, tk.END)

    def start_conversion(self):
        if not self.source_dir.get():
            messagebox.showerror("错误", "请选择源目录")
            return

        if not os.path.exists(self.source_dir.get()):
            messagebox.showerror("错误", "选择的目录不存在")
            return

        if self.is_processing:
            return

        self.is_processing = True
        self.start_button.config(state="disabled")

        thread = threading.Thread(target=self.convert_files, args=(False,))
        thread.daemon = True
        thread.start()

    def dry_run(self):
        if not self.source_dir.get():
            messagebox.showerror("错误", "请选择源目录")
            return

        if not os.path.exists(self.source_dir.get()):
            messagebox.showerror("错误", "选择的目录不存在")
            return

        if self.is_processing:
            return

        self.is_processing = True
        self.start_button.config(state="disabled")

        thread = threading.Thread(target=self.convert_files, args=(True,))
        thread.daemon = True
        thread.start()

    def convert_files(self, dry_run=False):
        try:
            source_dir = self.source_dir.get()
            target_format = self.target_format.get()
            delete_original = self.delete_original.get()
            quality = self.quality_var.get()

            self.log_message(f"开始处理目录: {source_dir}")
            self.log_message(f"目标格式: {target_format}")
            if target_format.upper() == 'JPEG':
                self.log_message(f"JPEG质量: {quality}")
            self.log_message(f"删除原文件: {'是' if delete_original else '否'}")
            self.log_message(f"模拟运行: {'是' if dry_run else '否'}")
            self.log_message("-" * 50)

            # 统计文件数量
            bmp_files = []
            for root, dirs, files in os.walk(source_dir):
                for file in files:
                    if file.lower().endswith('.bmp'):
                        bmp_files.append(Path(root) / file)

            total_files = len(bmp_files)
            converted_count = 0
            error_count = 0

            self.progress['maximum'] = total_files
            self.progress['value'] = 0

            for source_path in bmp_files:
                try:
                    # 生成目标文件名
                    target_filename = source_path.stem + '.' + target_format.lower()
                    target_path = source_path.parent / target_filename

                    # 获取原文件的修改时间
                    original_mtime = os.path.getmtime(source_path)

                    self.log_message(f"处理: {source_path}")

                    if not dry_run:
                        # 打开BMP文件
                        with Image.open(source_path) as img:
                            # 转换为RGB模式（如果需要）
                            if img.mode != 'RGB' and target_format.upper() == 'JPEG':
                                img = img.convert('RGB')

                            # 保存为指定格式
                            if target_format.upper() == 'JPEG':
                                img.save(target_path, 'JPEG', quality=quality)
                            else:
                                img.save(target_path, target_format.upper())

                        # 设置目标文件的修改时间为原文件的修改时间
                        os.utime(target_path, (original_mtime, original_mtime))

                        # 如果选择删除原文件
                        if delete_original:
                            os.remove(source_path)
                            self.log_message(f"  → 已删除原文件")

                    converted_count += 1
                    self.log_message(f"  → 已转换为: {target_path}")

                except Exception as e:
                    error_count += 1
                    self.log_message(f"  → 错误: {str(e)}")

                self.progress['value'] += 1
                self.status_var.set(f"处理中... {converted_count + error_count}/{total_files}")
                self.root.update()

            self.log_message("-" * 50)
            self.log_message(f"处理完成!")
            self.log_message(f"成功转换: {converted_count} 个文件")
            self.log_message(f"错误文件: {error_count} 个")

            if dry_run:
                self.log_message("注意: 当前为模拟运行模式，未实际执行任何操作")

            messagebox.showinfo("完成", f"处理完成!\n成功转换: {converted_count} 个文件\n错误文件: {error_count} 个")

        except Exception as e:
            self.log_message(f"处理过程中发生错误: {str(e)}")
            messagebox.showerror("错误", f"处理过程中发生错误: {str(e)}")

        finally:
            self.is_processing = False
            self.start_button.config(state="normal")
            self.status_var.set("就绪")


def main():
    root = tk.Tk()
    app = BMPConverterGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()

# <code_end>
# <code_start project_name=BMP转换工具 filename=requirements.txt title=项目依赖文件 entrypoint=false runnable=false project_final_file=true>
# Pillow>=9.0.0
# <code_end>
#
# 该BMP转换工具具有以下功能特点：
#
# **GUI界面功能**
# - 直观的目录选择界面，支持浏览文件夹
# - 多种输出格式选择（PNG、JPEG、TIFF、WEBP）
# - 选项配置：是否删除原文件、模拟运行模式
# - 实时进度显示和详细处理日志
# - 状态栏显示当前处理状态
#
# **文件处理能力**
# - 递归遍历所有子目录，保持原有目录结构
# - 自动识别BMP文件并进行格式转换
# - 保留原文件的修改日期时间戳
# - 完整的错误处理和用户提示
#
# **打包为可执行文件**
# 使用PyInstaller打包命令：`pyinstaller --onefile --windowed bmp_converter_gui.py`
#
# 该工具可以方便地批量处理大量BMP文件，同时保持原有的文件组织结构和时间信息，适合需要转换图片格式的用户使用