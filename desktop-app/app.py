"""
案件档案归档工具 v1.5.0
轻量级桌面应用 - Python + Tkinter
"""
import os
import sys
import shutil
import json
from pathlib import Path
from tkinter import *
from tkinter import filedialog, messagebox, scrolledtext
import webbrowser

# 分类规则
CLASSIFICATION = [
    (["强制执行", "执行裁定", "限制消费", "拘留决定", "财产线索", "终结申请", "执行授权", "执行异议"], "07执行材料"),
    (["委托书", "委托合同", "风险告知", "授权书", "身份证", "营业执照", "所函"], "01委托手续"),
    (["类案", "检索报告"], "02类案报告"),
    (["证据", "赔偿清单", "质证意见", "阅卷笔录", "会见笔录", "接待笔录", "鉴定", "公证书"], "03证据档案"),
    (["起诉状", "答辩状", "代理词", "上诉状", "申请书", "异议书", "代理意见"], "04法律文书"),
    (["传票", "判决书", "裁定书", "调解书", "应诉通知书", "举证通知书", "受理通知书"], "05法院文书"),
    (["庭审提纲", "庭审笔录", "开庭笔录"], "06庭审材料"),
    (["案件总结", "结案报告", "复盘报告"], "08案件总结"),
    (["案件日志", "案件分析", "工作笔记", "工作记录"], "09工作记录"),
]

# 排除的文件/文件夹
EXCLUDE = {".git", "__pycache__", "案卷目录清单.html", "案卷目录清单.hta"}


class ArchiveApp:
    def __init__(self, root):
        self.root = root
        self.root.title("案件档案归档工具 v1.5.0")
        self.root.geometry("700x550")
        self.root.resizable(True, True)
        
        self.case_path = StringVar()
        self.files = []
        self.classification = {}
        
        self.create_ui()
    
    def create_ui(self):
        # 标题
        Label(self.root, text="案件档案归档工具", font=("微软雅黑", 16, "bold")).pack(pady=10)
        Label(self.root, text="将案件材料整理成标准化9目录结构", font=("宋体", 9), fg="gray").pack()
        
        # 选择路径区域
        frame = Frame(self.root)
        frame.pack(fill=X, padx=20, pady=10)
        
        Label(frame, text="案件文件夹:").pack(side=LEFT)
        Entry(frame, textvariable=self.case_path, width=50).pack(side=LEFT, padx=5)
        Button(frame, text="浏览...", command=self.browse_folder).pack(side=LEFT)
        Button(frame, text="扫描", command=self.scan_files, bg="#4472C4", fg="white").pack(side=LEFT, padx=5)
        
        # 预览区域
        Label(self.root, text="文件预览:", anchor=W).pack(fill=X, padx=20)
        
        self.preview = scrolledtext.ScrolledText(self.root, height=18, font=("Consolas", 9))
        self.preview.pack(fill=BOTH, expand=True, padx=20, pady=5)
        
        # 按钮区域
        btn_frame = Frame(self.root)
        btn_frame.pack(fill=X, padx=20, pady=10)
        
        Button(btn_frame, text="执行归档", command=self.run_archive, bg="#2e7d32", fg="white", 
               font=("微软雅黑", 10), height=2).pack(side=LEFT, fill=X, expand=True, padx=2)
        Button(btn_frame, text="打开目录清单", command=self.open_manifest, state=DISABLED,
               font=("微软雅黑", 10), height=2).pack(side=LEFT, fill=X, expand=True, padx=2)
        Button(btn_frame, text="清空", command=self.clear).pack(side=LEFT, padx=2)
        
        self.status_label = Label(self.root, text="就绪", fg="gray", anchor=W)
        self.status_label.pack(fill=X, padx=20, pady=5)
        
        self.manifest_path = None
    
    def browse_folder(self):
        folder = filedialog.askdirectory(title="选择案件文件夹")
        if folder:
            self.case_path.set(folder)
    
    def classify_file(self, filename):
        name_lower = filename.lower()
        for keywords, target in CLASSIFICATION:
            for kw in keywords:
                if kw.lower() in name_lower:
                    return target
        return None
    
    def scan_files(self):
        path = self.case_path.get().strip()
        if not path or not os.path.isdir(path):
            messagebox.showwarning("提示", "请选择有效的案件文件夹")
            return
        
        self.files = []
        self.classification = {}
        
        for root, dirs, files in os.walk(path):
            dirs[:] = [d for d in dirs if d not in EXCLUDE]
            for f in files:
                if f in EXCLUDE or f.startswith("."):
                    continue
                rel_path = os.path.relpath(os.path.join(root, f), path)
                category = self.classify_file(f)
                if category:
                    if category not in self.classification:
                        self.classification[category] = []
                    self.classification[category].append(f)
                else:
                    if "00未分类" not in self.classification:
                        self.classification["00未分类"] = []
                    self.classification["00未分类"].append(f)
                self.files.append(rel_path)
        
        self.preview.delete(1.0, END)
        self.preview.insert(END, f"扫描完成，共发现 {len(self.files)} 个文件\n")
        self.preview.insert(END, "=" * 50 + "\n\n")
        
        for cat in sorted(self.classification.keys()):
            files = self.classification[cat]
            self.preview.insert(END, f"📁 {cat}/\n")
            for f in files:
                self.preview.insert(END, f"   └── {f}\n")
            self.preview.insert(END, "\n")
        
        self.status_label.config(text=f"就绪：{len(self.files)} 个文件将归档到9个标准目录")
    
    def run_archive(self):
        path = self.case_path.get().strip()
        if not path:
            return
        
        try:
            self.preview.delete(1.0, END)
            self.preview.insert(END, "开始归档...\n")
            self.root.update()
            
            # 创建目录
            dirs_created = []
            for i in range(1, 10):
                d = os.path.join(path, f"0{i}")
                if not os.path.exists(d):
                    os.makedirs(d)
                    dirs_created.append(f"0{i}")
            
            # 移动文件
            files_moved = 0
            for cat, files in self.classification.items():
                if cat == "00未分类":
                    continue
                target_dir = os.path.join(path, cat)
                for f in files:
                    src = None
                    for root, _, fnames in os.walk(path):
                        if f in fnames:
                            src = os.path.join(root, f)
                            break
                    if src and os.path.exists(src):
                        dst = os.path.join(target_dir, f)
                        if src != dst:
                            shutil.move(src, dst)
                            files_moved += 1
            
            # 生成HTML目录清单
            manifest = self.generate_html(path)
            manifest_path = os.path.join(path, "案卷目录清单.html")
            with open(manifest_path, "w", encoding="utf-8") as f:
                f.write(manifest)
            
            self.manifest_path = manifest_path
            
            msg = f"归档完成！\n\n创建目录: {len(dirs_created)} 个\n移动文件: {files_moved} 个\n生成清单: 案卷目录清单.html"
            self.preview.insert(END, msg)
            self.status_label.config(text="归档完成！")
            
            messagebox.showinfo("完成", msg)
            
            # 启用打开按钮
            for child in self.root.pack_slaves():
                if isinstance(child, Frame):
                    for btn in child.pack_slaves():
                        if isinstance(btn, Button) and btn.cget("text") == "打开目录清单":
                            btn.config(state=NORMAL)
            
        except Exception as e:
            messagebox.showerror("错误", str(e))
    
    def generate_html(self, case_path):
        case_name = os.path.basename(case_path)
        
        html = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<title>''' + case_name + ''' 案卷目录清单</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:SimSun,serif;max-width:920px;margin:0 auto;padding:24px;font-size:14px;color:#333}
h1{text-align:center;font-family:SimHei;font-size:20px;margin-bottom:4px}
.subtitle{text-align:center;color:#888;font-size:12px;margin-bottom:20px}
h2{font-family:SimHei;font-size:15px;border-bottom:2px solid #4472C4;padding-bottom:4px;margin-top:28px}
table{width:100%;border-collapse:collapse;margin:6px 0}
th,td{border:1px solid #aaa;padding:4px 8px;text-align:left;font-size:13px}
th{background:#4472C4;color:#fff}
tr:nth-child(even){background:#f2f2f2}
a{color:#0563C1;text-decoration:none}
a:hover{text-decoration:underline}
.info td:first-child{width:120px;color:#555;background:#eef}
.footer{text-align:center;margin-top:36px;padding-top:10px;border-top:1px solid #ccc;color:#999;font-size:11px}
</style>
</head>
<body>
<h1>''' + case_name + ''' 案卷目录清单</h1>
<p class="subtitle">由案件档案归档工具生成</p>

<table class="info">
<tr><td>案件名称</td><td>''' + case_name + '''</td></tr>
<tr><td>归档日期</td><td>''' + '''</td></tr>
</table>
'''
        
        import datetime
        html = html.replace("归档日期</td><td>", f"归档日期</td><td>{datetime.date.today()}")
        
        dir_names = {
            "01": "委托手续", "02": "类案报告", "03": "证据档案", "04": "法律文书",
            "05": "法院文书", "06": "庭审材料", "07": "执行材料", "08": "案件总结", "09": "工作记录"
        }
        
        for i in range(1, 10):
            cat = f"0{i}"
            html += f"\n<h2>{cat} {dir_names.get(cat, '')}</h2>\n"
            html += "<table><tr><th>序号</th><th>文件名</th><th>格式</th></tr>\n"
            
            cat_dir = os.path.join(case_path, cat)
            if os.path.exists(cat_dir):
                files = [f for f in os.listdir(cat_dir) if os.path.isfile(os.path.join(cat_dir, f))]
                if files:
                    for idx, f in enumerate(sorted(files), 1):
                        ext = os.path.splitext(f)[1].upper()[1:]
                        html += f'<tr><td>{idx}</td><td><a href="{cat}/{f}">{f}</a></td><td>{ext}</td></tr>\n'
                else:
                    html += '<tr><td colspan="3" style="color:#999">（暂无文件）</td></tr>\n'
            else:
                html += '<tr><td colspan="3" style="color:#999">（暂无文件）</td></tr>\n'
            html += "</table>\n"
        
        html += '''
<div class="footer">
案件档案归档工具 v1.5.0<br>
刘红律师 | 电话/微信：13813746372
</div>
</body>
</html>'''
        
        return html
    
    def open_manifest(self):
        if self.manifest_path and os.path.exists(self.manifest_path):
            webbrowser.open(self.manifest_path)
    
    def clear(self):
        self.case_path.set("")
        self.files = []
        self.classification = {}
        self.preview.delete(1.0, END)
        self.status_label.config(text="就绪")


if __name__ == "__main__":
    root = Tk()
    app = ArchiveApp(root)
    root.mainloop()
