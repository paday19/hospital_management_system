import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector
from datetime import datetime


class HospitalDBMS:
    def __init__(self, root):
        self.root = root
        self.root.title("医院数据库管理系统")
        self.root.geometry("1200x700")

        # 数据库连接配置
        self.db_config = {
            'host': 'localhost',
            'user': 'root',
            'password': '123456',  # 请修改为你的MySQL密码
            'database': 'hospital_db'
        }

        # 中文表名映射
        self.table_names = {
            '科室表': 'Departments',
            '医生表': 'Doctors',
            '患者表': 'Patients',
            '挂号记录表': 'Appointments'
        }

        self.table_display_names = {
            'Departments': '科室表',
            'Doctors': '医生表',
            'Patients': '患者表',
            'Appointments': '挂号记录表'
        }

        # 中文字段名映射（用于显示）
        self.column_display_names = {
            # 科室表
            'dept_id': '科室ID',
            'dept_name': '科室名称',
            'location': '位置',
            # 医生表
            'doc_id': '医生ID',
            'name': '姓名',
            'title': '职称',
            'dept_id': '科室ID',
            # 患者表
            'pat_id': '患者ID',
            'name': '姓名',
            'gender': '性别',
            'age': '年龄',
            # 挂号记录表
            'app_id': '挂号ID',
            'pat_id': '患者ID',
            'doc_id': '医生ID',
            'fee': '挂号费',
            'app_time': '挂号时间'
        }

        # 连接到数据库
        self.connect_db()

        # 创建主界面
        self.create_main_interface()

        # 初始化时显示科室表
        self.show_table_data("科室表")

    def connect_db(self):
        """连接到MySQL数据库"""
        try:
            self.conn = mysql.connector.connect(**self.db_config)
            self.cursor = self.conn.cursor()
            print("数据库连接成功！")
        except mysql.connector.Error as err:
            messagebox.showerror("数据库连接错误", f"错误信息: {err}")
            self.root.destroy()

    def create_main_interface(self):
        """创建主界面"""
        # 创建顶部框架
        top_frame = tk.Frame(self.root, bg="#2c3e50", height=80)
        top_frame.pack(fill=tk.X)
        top_frame.pack_propagate(False)

        # 标题
        title_label = tk.Label(top_frame, text="医院数据库管理系统",
                               font=("Microsoft YaHei", 24, "bold"),
                               fg="white", bg="#2c3e50")
        title_label.pack(pady=20)

        # 创建主内容框架
        main_frame = tk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # 左侧功能面板
        left_panel = tk.Frame(main_frame, width=300, bg="#ecf0f1")
        left_panel.pack(side=tk.LEFT, fill=tk.Y)
        left_panel.pack_propagate(False)

        # 右侧显示面板
        right_panel = tk.Frame(main_frame, bg="white")
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))

        # 创建功能按钮
        self.create_function_buttons(left_panel)

        # 创建表格显示区域
        self.create_table_display(right_panel)

    def create_function_buttons(self, parent):
        """创建功能按钮"""
        # 表格管理部分
        table_frame = tk.LabelFrame(parent, text="表格管理", font=("Microsoft YaHei", 12, "bold"),
                                    bg="#ecf0f1", padx=10, pady=10)
        table_frame.pack(fill=tk.X, padx=10, pady=10)

        # 使用中文表名
        chinese_tables = ["科室表", "医生表", "患者表", "挂号记录表"]
        for table in chinese_tables:
            btn = tk.Button(table_frame, text=table, font=("Microsoft YaHei", 10),
                            command=lambda t=table: self.show_table_data(t),
                            bg="#3498db", fg="white", width=20, height=2)
            btn.pack(pady=5)

        # 功能模块部分
        func_frame = tk.LabelFrame(parent, text="功能模块", font=("Microsoft YaHei", 12, "bold"),
                                   bg="#ecf0f1", padx=10, pady=10)
        func_frame.pack(fill=tk.X, padx=10, pady=10)

        # 功能1：专家号查询
        btn_func1 = tk.Button(func_frame, text="1. 专家号查询", font=("Microsoft YaHei", 10),
                              command=self.expert_query,
                              bg="#2ecc71", fg="white", width=20, height=2)
        btn_func1.pack(pady=5)

        # 功能2：科室热度统计
        btn_func2 = tk.Button(func_frame, text="2. 科室热度统计", font=("Microsoft YaHei", 10),
                              command=self.department_stats,
                              bg="#e74c3c", fg="white", width=20, height=2)
        btn_func2.pack(pady=5)

        # 功能3：患者历史记录
        btn_func3 = tk.Button(func_frame, text="3. 患者历史记录", font=("Microsoft YaHei", 10),
                              command=self.patient_history,
                              bg="#f39c12", fg="white", width=20, height=2)
        btn_func3.pack(pady=5)

        # 功能4：高频医生筛选
        btn_func4 = tk.Button(func_frame, text="4. 高频医生筛选", font=("Microsoft YaHei", 10),
                              command=self.popular_doctors,
                              bg="#9b59b6", fg="white", width=20, height=2)
        btn_func4.pack(pady=5)

        # 数据操作按钮
        op_frame = tk.LabelFrame(parent, text="数据操作", font=("Microsoft YaHei", 12, "bold"),
                                 bg="#ecf0f1", padx=10, pady=10)
        op_frame.pack(fill=tk.X, padx=10, pady=10)

        # 使用grid布局确保所有按钮都显示
        btn_add = tk.Button(op_frame, text="添加记录", font=("Microsoft YaHei", 10),
                            command=self.add_record,
                            bg="#1abc9c", fg="white", width=18, height=2)
        btn_add.grid(row=0, column=0, padx=5, pady=5)

        btn_update = tk.Button(op_frame, text="修改记录", font=("Microsoft YaHei", 10),
                               command=self.update_record,
                               bg="#d35400", fg="white", width=18, height=2)
        btn_update.grid(row=0, column=1, padx=5, pady=5)

        btn_delete = tk.Button(op_frame, text="删除记录", font=("Microsoft YaHei", 10),
                               command=self.delete_record,
                               bg="#c0392b", fg="white", width=18, height=2)
        btn_delete.grid(row=0, column=2, padx=5, pady=5)

        # 配置网格权重，使按钮居中
        op_frame.columnconfigure(0, weight=1)
        op_frame.columnconfigure(1, weight=1)
        op_frame.columnconfigure(2, weight=1)

        # 刷新按钮
        btn_refresh = tk.Button(parent, text="刷新数据", font=("Microsoft YaHei", 10),
                                command=self.refresh_data,
                                bg="#34495e", fg="white", width=20, height=2)
        btn_refresh.pack(pady=20)

    def create_table_display(self, parent):
        """创建表格显示区域"""
        # 标题框架
        title_frame = tk.Frame(parent, bg="white")
        title_frame.pack(fill=tk.X, pady=(0, 5))

        self.table_title_var = tk.StringVar()
        self.table_title_var.set("当前显示: 科室表")
        table_title = tk.Label(title_frame, textvariable=self.table_title_var,
                               font=("Microsoft YaHei", 12, "bold"),
                               bg="white", fg="#2c3e50")
        table_title.pack(side=tk.LEFT)

        # 创建Treeview框架
        tree_frame = tk.Frame(parent)
        tree_frame.pack(fill=tk.BOTH, expand=True)

        # 创建滚动条
        vsb = ttk.Scrollbar(tree_frame, orient="vertical")
        vsb.pack(side=tk.RIGHT, fill=tk.Y)

        hsb = ttk.Scrollbar(tree_frame, orient="horizontal")
        hsb.pack(side=tk.BOTTOM, fill=tk.X)

        # 创建Treeview
        self.tree = ttk.Treeview(tree_frame,
                                 yscrollcommand=vsb.set,
                                 xscrollcommand=hsb.set,
                                 selectmode="browse")
        self.tree.pack(fill=tk.BOTH, expand=True)

        # 配置滚动条
        vsb.config(command=self.tree.yview)
        hsb.config(command=self.tree.xview)

        # 状态栏
        self.status_var = tk.StringVar()
        self.status_var.set("就绪")
        status_bar = tk.Label(parent, textvariable=self.status_var,
                              bd=1, relief=tk.SUNKEN, anchor=tk.W,
                              font=("Microsoft YaHei", 10))
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)

    def show_table_data(self, table_name_chinese):
        """显示指定表的数据"""
        try:
            # 获取对应的英文表名
            if table_name_chinese in self.table_names:
                table_name_english = self.table_names[table_name_chinese]
            else:
                # 如果已经是英文，直接使用
                table_name_english = table_name_chinese
                # 获取中文显示名
                table_name_chinese = self.table_display_names.get(table_name_english, table_name_english)

            # 清空现有数据
            self.tree.delete(*self.tree.get_children())

            # 获取表结构
            self.cursor.execute(f"DESCRIBE {table_name_english}")
            columns = self.cursor.fetchall()

            # 获取字段名（英文）并转换为中文显示
            column_names_english = [col[0] for col in columns]
            column_names_chinese = [self.column_display_names.get(col, col) for col in column_names_english]

            # 配置Treeview列
            self.tree["columns"] = column_names_english
            self.tree.column("#0", width=0, stretch=tk.NO)

            for eng_col, chi_col in zip(column_names_english, column_names_chinese):
                self.tree.column(eng_col, width=100, minwidth=50)
                self.tree.heading(eng_col, text=chi_col)

            # 获取数据
            self.cursor.execute(f"SELECT * FROM {table_name_english}")
            rows = self.cursor.fetchall()

            # 插入数据
            for i, row in enumerate(rows):
                self.tree.insert("", tk.END, text="", values=row)

            # 更新标题和状态
            self.table_title_var.set(f"当前显示: {table_name_chinese}")
            self.status_var.set(f"显示表: {table_name_chinese} - 共 {len(rows)} 条记录")
            self.current_table_chinese = table_name_chinese
            self.current_table_english = table_name_english

        except mysql.connector.Error as err:
            messagebox.showerror("查询错误", f"错误信息: {err}")

    def expert_query(self):
        """功能模块1：专家号查询"""
        dialog = tk.Toplevel(self.root)
        dialog.title("专家号查询")
        dialog.geometry("600x500")
        dialog.transient(self.root)
        dialog.grab_set()

        # 获取所有科室
        try:
            self.cursor.execute("SELECT dept_id, dept_name FROM Departments")
            departments = self.cursor.fetchall()
        except mysql.connector.Error as err:
            messagebox.showerror("查询错误", f"错误信息: {err}")
            return

        # 创建界面
        tk.Label(dialog, text="选择科室:", font=("Microsoft YaHei", 12)).pack(pady=10)

        # 科室选择
        dept_var = tk.StringVar()
        dept_combo = ttk.Combobox(dialog, textvariable=dept_var,
                                  values=[dept[1] for dept in departments],
                                  state="readonly", width=30)
        dept_combo.pack(pady=10)

        # 查询按钮
        btn_query = tk.Button(dialog, text="查询专家医生", font=("Microsoft YaHei", 10),
                              command=lambda: self.execute_expert_query(dept_combo.get(), dialog),
                              bg="#2ecc71", fg="white", width=20, height=2)
        btn_query.pack(pady=20)

        # 结果框架
        result_frame = tk.Frame(dialog)
        result_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # 创建Treeview显示结果
        vsb = ttk.Scrollbar(result_frame, orient="vertical")
        vsb.pack(side=tk.RIGHT, fill=tk.Y)

        result_tree = ttk.Treeview(result_frame,
                                   columns=("医生ID", "医生姓名", "职称", "科室", "位置"),
                                   yscrollcommand=vsb.set, height=10)
        result_tree.pack(fill=tk.BOTH, expand=True)
        vsb.config(command=result_tree.yview)

        # 设置列
        result_tree.heading("#0", text="", anchor=tk.W)
        result_tree.column("#0", width=0, stretch=tk.NO)

        cols = ["医生ID", "医生姓名", "职称", "科室", "位置"]
        for col in cols:
            result_tree.heading(col, text=col)
            result_tree.column(col, width=100)

        dialog.result_tree = result_tree

    def execute_expert_query(self, dept_name, dialog):
        """执行专家号查询"""
        if not dept_name:
            messagebox.showwarning("输入错误", "请选择科室")
            return

        try:
            # 清空现有数据
            dialog.result_tree.delete(*dialog.result_tree.get_children())

            # 执行查询：连接Doctors和Departments表，筛选主任医师
            query = """
            SELECT d.doc_id, d.name, d.title, dept.dept_name, dept.location
            FROM Doctors d
            JOIN Departments dept ON d.dept_id = dept.dept_id
            WHERE d.title = '主任医师' AND dept.dept_name = %s
            """

            self.cursor.execute(query, (dept_name,))
            results = self.cursor.fetchall()

            # 显示结果
            for row in results:
                dialog.result_tree.insert("", tk.END, values=row)

            if not results:
                messagebox.showinfo("查询结果", f"科室 '{dept_name}' 没有主任医师")

        except mysql.connector.Error as err:
            messagebox.showerror("查询错误", f"错误信息: {err}")

    def department_stats(self):
        """功能模块2：科室热度统计"""
        dialog = tk.Toplevel(self.root)
        dialog.title("科室热度统计")
        dialog.geometry("800x500")
        dialog.transient(self.root)
        dialog.grab_set()

        # 标题
        tk.Label(dialog, text="各科室挂号总人数和总收入统计",
                 font=("Microsoft YaHei", 14, "bold")).pack(pady=10)

        # 查询按钮
        btn_query = tk.Button(dialog, text="查询统计", font=("Microsoft YaHei", 10),
                              command=lambda: self.execute_department_stats(dialog),
                              bg="#e74c3c", fg="white", width=20, height=2)
        btn_query.pack(pady=10)

        # 结果框架
        result_frame = tk.Frame(dialog)
        result_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # 创建Treeview显示结果
        vsb = ttk.Scrollbar(result_frame, orient="vertical")
        vsb.pack(side=tk.RIGHT, fill=tk.Y)

        result_tree = ttk.Treeview(result_frame,
                                   columns=("科室ID", "科室名称", "位置", "挂号人数", "总收入"),
                                   yscrollcommand=vsb.set, height=15)
        result_tree.pack(fill=tk.BOTH, expand=True)
        vsb.config(command=result_tree.yview)

        # 设置列
        result_tree.heading("#0", text="", anchor=tk.W)
        result_tree.column("#0", width=0, stretch=tk.NO)

        cols = ["科室ID", "科室名称", "位置", "挂号人数", "总收入"]
        for col in cols:
            result_tree.heading(col, text=col)
            result_tree.column(col, width=120)

        dialog.result_tree = result_tree

    def execute_department_stats(self, dialog):
        """执行科室热度统计"""
        try:
            # 清空现有数据
            dialog.result_tree.delete(*dialog.result_tree.get_children())

            # 执行聚合查询
            query = """
            SELECT 
                d.dept_id,
                d.dept_name,
                d.location,
                COUNT(DISTINCT a.pat_id) as patient_count,
                COALESCE(SUM(a.fee), 0) as total_income
            FROM Departments d
            LEFT JOIN Doctors doc ON d.dept_id = doc.dept_id
            LEFT JOIN Appointments a ON doc.doc_id = a.doc_id
            GROUP BY d.dept_id, d.dept_name, d.location
            ORDER BY total_income DESC
            """

            self.cursor.execute(query)
            results = self.cursor.fetchall()

            # 显示结果
            for row in results:
                formatted_row = (
                    row[0],
                    row[1],
                    row[2] if row[2] else "",
                    row[3] if row[3] else 0,
                    f"¥{row[4]:.2f}" if row[4] else "¥0.00"
                )
                dialog.result_tree.insert("", tk.END, values=formatted_row)

        except mysql.connector.Error as err:
            messagebox.showerror("查询错误", f"错误信息: {err}")

    def patient_history(self):
        """功能模块3：患者历史记录"""
        dialog = tk.Toplevel(self.root)
        dialog.title("患者历史记录查询")
        dialog.geometry("900x500")
        dialog.transient(self.root)
        dialog.grab_set()

        # 输入患者姓名
        input_frame = tk.Frame(dialog)
        input_frame.pack(pady=20)

        tk.Label(input_frame, text="患者姓名:", font=("Microsoft YaHei", 12)).pack(side=tk.LEFT, padx=5)

        patient_var = tk.StringVar()
        patient_entry = tk.Entry(input_frame, textvariable=patient_var,
                                 font=("Microsoft YaHei", 12), width=30)
        patient_entry.pack(side=tk.LEFT, padx=5)

        # 查询按钮
        btn_query = tk.Button(dialog, text="查询历史记录", font=("Microsoft YaHei", 10),
                              command=lambda: self.execute_patient_history(patient_var.get(), dialog),
                              bg="#f39c12", fg="white", width=20, height=2)
        btn_query.pack(pady=10)

        # 结果框架
        result_frame = tk.Frame(dialog)
        result_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # 创建Treeview显示结果
        vsb = ttk.Scrollbar(result_frame, orient="vertical")
        vsb.pack(side=tk.RIGHT, fill=tk.Y)

        result_tree = ttk.Treeview(result_frame,
                                   columns=("挂号ID", "患者姓名", "医生姓名", "科室", "挂号费", "挂号时间"),
                                   yscrollcommand=vsb.set, height=15)
        result_tree.pack(fill=tk.BOTH, expand=True)
        vsb.config(command=result_tree.yview)

        # 设置列
        result_tree.heading("#0", text="", anchor=tk.W)
        result_tree.column("#0", width=0, stretch=tk.NO)

        cols = ["挂号ID", "患者姓名", "医生姓名", "科室", "挂号费", "挂号时间"]
        for col in cols:
            result_tree.heading(col, text=col)
            result_tree.column(col, width=120)

        dialog.result_tree = result_tree

    def execute_patient_history(self, patient_name, dialog):
        """执行患者历史记录查询"""
        if not patient_name:
            messagebox.showwarning("输入错误", "请输入患者姓名")
            return

        try:
            # 清空现有数据
            dialog.result_tree.delete(*dialog.result_tree.get_children())

            # 执行多表连接查询
            query = """
            SELECT 
                a.app_id,
                p.name as patient_name,
                d.name as doctor_name,
                dept.dept_name,
                a.fee,
                a.app_time
            FROM Appointments a
            JOIN Patients p ON a.pat_id = p.pat_id
            JOIN Doctors d ON a.doc_id = d.doc_id
            JOIN Departments dept ON d.dept_id = dept.dept_id
            WHERE p.name LIKE %s
            ORDER BY a.app_time DESC
            """

            self.cursor.execute(query, (f"%{patient_name}%",))
            results = self.cursor.fetchall()

            # 显示结果
            for row in results:
                formatted_row = (
                    row[0],
                    row[1],
                    row[2],
                    row[3],
                    f"¥{row[4]:.2f}",
                    row[5].strftime("%Y-%m-%d %H:%M") if row[5] else ""
                )
                dialog.result_tree.insert("", tk.END, values=formatted_row)

            if not results:
                messagebox.showinfo("查询结果", f"未找到患者 '{patient_name}' 的挂号记录")

        except mysql.connector.Error as err:
            messagebox.showerror("查询错误", f"错误信息: {err}")

    def popular_doctors(self):
        """功能模块4：高频医生筛选"""
        dialog = tk.Toplevel(self.root)
        dialog.title("高频医生筛选")
        dialog.geometry("800x500")
        dialog.transient(self.root)
        dialog.grab_set()

        # 标题
        tk.Label(dialog, text="挂号数量超过平均值的医生",
                 font=("Microsoft YaHei", 14, "bold")).pack(pady=10)

        # 查询按钮
        btn_query = tk.Button(dialog, text="查询高频医生", font=("Microsoft YaHei", 10),
                              command=lambda: self.execute_popular_doctors(dialog),
                              bg="#9b59b6", fg="white", width=20, height=2)
        btn_query.pack(pady=10)

        # 结果框架
        result_frame = tk.Frame(dialog)
        result_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # 创建Treeview显示结果
        vsb = ttk.Scrollbar(result_frame, orient="vertical")
        vsb.pack(side=tk.RIGHT, fill=tk.Y)

        result_tree = ttk.Treeview(result_frame,
                                   columns=("医生ID", "医生姓名", "职称", "科室", "挂号数量"),
                                   yscrollcommand=vsb.set, height=15)
        result_tree.pack(fill=tk.BOTH, expand=True)
        vsb.config(command=result_tree.yview)

        # 设置列
        result_tree.heading("#0", text="", anchor=tk.W)
        result_tree.column("#0", width=0, stretch=tk.NO)

        cols = ["医生ID", "医生姓名", "职称", "科室", "挂号数量"]
        for col in cols:
            result_tree.heading(col, text=col)
            result_tree.column(col, width=120)

        dialog.result_tree = result_tree

    def execute_popular_doctors(self, dialog):
        """执行高频医生筛选"""
        try:
            # 清空现有数据
            dialog.result_tree.delete(*dialog.result_tree.get_children())

            # 使用子查询找出挂号数量超过平均值的医生
            query = """
            SELECT 
                d.doc_id,
                d.name,
                d.title,
                dept.dept_name,
                COUNT(a.app_id) as appointment_count
            FROM Doctors d
            LEFT JOIN Appointments a ON d.doc_id = a.doc_id
            LEFT JOIN Departments dept ON d.dept_id = dept.dept_id
            GROUP BY d.doc_id, d.name, d.title, dept.dept_name
            HAVING COUNT(a.app_id) > (
                SELECT AVG(app_count) 
                FROM (
                    SELECT COUNT(app_id) as app_count 
                    FROM Appointments 
                    GROUP BY doc_id
                ) as temp
            )
            ORDER BY appointment_count DESC
            """

            self.cursor.execute(query)
            results = self.cursor.fetchall()

            # 显示结果
            for row in results:
                dialog.result_tree.insert("", tk.END, values=row)

            if not results:
                messagebox.showinfo("查询结果", "没有医生挂号数量超过平均值")

        except mysql.connector.Error as err:
            messagebox.showerror("查询错误", f"错误信息: {err}")

    def add_record(self):
        """添加记录"""
        if not hasattr(self, 'current_table_chinese'):
            messagebox.showwarning("操作错误", "请先选择一个表格")
            return

        dialog = tk.Toplevel(self.root)
        dialog.title(f"添加记录 - {self.current_table_chinese}")
        dialog.geometry("500x600")
        dialog.transient(self.root)
        dialog.grab_set()

        # 获取表结构
        try:
            self.cursor.execute(f"DESCRIBE {self.current_table_english}")
            columns = self.cursor.fetchall()
        except mysql.connector.Error as err:
            messagebox.showerror("错误", f"获取表结构失败: {err}")
            return

        # 创建输入字段
        entries = {}

        tk.Label(dialog, text=f"为 {self.current_table_chinese} 添加新记录",
                 font=("Microsoft YaHei", 12, "bold")).pack(pady=10)

        input_frame = tk.Frame(dialog)
        input_frame.pack(padx=20, pady=10, fill=tk.BOTH, expand=True)

        for i, col in enumerate(columns):
            col_name = col[0]
            col_type = col[1]
            col_name_chinese = self.column_display_names.get(col_name, col_name)

            # 跳过自增主键
            if 'auto_increment' in col[2].lower():
                continue

            tk.Label(input_frame, text=f"{col_name_chinese} ({col_type}):",
                     anchor=tk.W).grid(row=i, column=0, sticky=tk.W, pady=5)

            # 根据不同表设置不同的输入方式
            if self.current_table_chinese == "挂号记录表":
                # 挂号记录表：患者ID和医生ID使用下拉列表，其他使用输入框
                if col_name in ['pat_id', 'doc_id']:
                    if col_name == 'pat_id':
                        # 获取患者列表
                        self.cursor.execute("SELECT pat_id, name FROM Patients")
                        patients = self.cursor.fetchall()
                        pat_dict = {f"{pat[1]} (ID:{pat[0]})": pat[0] for pat in patients}

                        var = tk.StringVar()
                        combo = ttk.Combobox(input_frame, textvariable=var,
                                             values=list(pat_dict.keys()), state="readonly")
                        combo.grid(row=i, column=1, pady=5, sticky=tk.W + tk.E)
                        entries[col_name] = (var, pat_dict)
                    elif col_name == 'doc_id':
                        # 获取医生列表
                        self.cursor.execute("SELECT doc_id, name FROM Doctors")
                        docs = self.cursor.fetchall()
                        doc_dict = {f"{doc[1]} (ID:{doc[0]})": doc[0] for doc in docs}

                        var = tk.StringVar()
                        combo = ttk.Combobox(input_frame, textvariable=var,
                                             values=list(doc_dict.keys()), state="readonly")
                        combo.grid(row=i, column=1, pady=5, sticky=tk.W + tk.E)
                        entries[col_name] = (var, doc_dict)
                elif col_name == 'app_time':
                    var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d %H:%M"))
                    entry = tk.Entry(input_frame, textvariable=var)
                    entry.grid(row=i, column=1, pady=5, sticky=tk.W + tk.E)
                    entries[col_name] = var
                else:
                    var = tk.StringVar()
                    entry = tk.Entry(input_frame, textvariable=var)
                    entry.grid(row=i, column=1, pady=5, sticky=tk.W + tk.E)
                    entries[col_name] = var
            else:
                # 其他表：不使用下拉列表（除了医生表的科室ID）
                if self.current_table_chinese == "医生表" and col_name == 'dept_id':
                    # 医生表的科室ID使用下拉列表（因为是外键）
                    self.cursor.execute("SELECT dept_id, dept_name FROM Departments")
                    depts = self.cursor.fetchall()
                    dept_dict = {f"{dept[1]} (ID:{dept[0]})": dept[0] for dept in depts}

                    var = tk.StringVar()
                    combo = ttk.Combobox(input_frame, textvariable=var,
                                         values=list(dept_dict.keys()), state="readonly")
                    combo.grid(row=i, column=1, pady=5, sticky=tk.W + tk.E)
                    entries[col_name] = (var, dept_dict)
                elif col_name == 'gender':
                    var = tk.StringVar(value="男")
                    option_frame = tk.Frame(input_frame)
                    option_frame.grid(row=i, column=1, pady=5, sticky=tk.W)
                    tk.Radiobutton(option_frame, text="男", variable=var, value="男").pack(side=tk.LEFT)
                    tk.Radiobutton(option_frame, text="女", variable=var, value="女").pack(side=tk.LEFT)
                    entries[col_name] = var
                elif col_name == 'title':
                    # 职称使用输入框而不是下拉列表
                    var = tk.StringVar()
                    entry = tk.Entry(input_frame, textvariable=var)
                    entry.grid(row=i, column=1, pady=5, sticky=tk.W + tk.E)
                    entries[col_name] = var
                else:
                    var = tk.StringVar()
                    entry = tk.Entry(input_frame, textvariable=var)
                    entry.grid(row=i, column=1, pady=5, sticky=tk.W + tk.E)
                    entries[col_name] = var

        # 配置网格权重
        input_frame.columnconfigure(1, weight=1)

        # 按钮框架
        button_frame = tk.Frame(dialog)
        button_frame.pack(pady=20)

        btn_submit = tk.Button(button_frame, text="提交", font=("Microsoft YaHei", 10),
                               command=lambda: self.submit_add_record(entries, dialog),
                               bg="#1abc9c", fg="white", width=15)
        btn_submit.pack(side=tk.LEFT, padx=10)

        btn_cancel = tk.Button(button_frame, text="取消", font=("Microsoft YaHei", 10),
                               command=dialog.destroy,
                               bg="#95a5a6", fg="white", width=15)
        btn_cancel.pack(side=tk.LEFT, padx=10)

    def submit_add_record(self, entries, dialog):
        """提交添加记录"""
        try:
            # 构建列名和值
            columns = []
            values = []

            for col_name, entry in entries.items():
                if isinstance(entry, tuple):  # 对于有字典映射的字段
                    var, mapping = entry
                    selected = var.get()
                    if selected and selected in mapping:
                        value = mapping[selected]
                        columns.append(col_name)
                        values.append(value)
                    else:
                        # 如果没有选择，跳过这个字段
                        continue
                elif hasattr(entry, 'get'):  # 对于StringVar等
                    value = entry.get()
                    if value:  # 只添加非空值
                        columns.append(col_name)
                        values.append(value)

            if not columns:
                messagebox.showwarning("输入错误", "请至少输入一个字段")
                return

            # 构建SQL语句
            placeholders = ', '.join(['%s'] * len(values))
            column_names = ', '.join(columns)

            sql = f"INSERT INTO {self.current_table_english} ({column_names}) VALUES ({placeholders})"

            # 执行插入
            self.cursor.execute(sql, tuple(values))
            self.conn.commit()

            messagebox.showinfo("成功", "记录添加成功！")
            dialog.destroy()
            self.refresh_data()

        except mysql.connector.Error as err:
            messagebox.showerror("数据库错误", f"添加记录失败: {err}")
            self.conn.rollback()

    def update_record(self):
        """修改记录"""
        if not hasattr(self, 'current_table_chinese'):
            messagebox.showwarning("操作错误", "请先选择一个表格")
            return

        # 获取选中的记录
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("选择错误", "请先选择要修改的记录")
            return

        # 获取当前记录的值
        values = self.tree.item(selected[0], 'values')

        dialog = tk.Toplevel(self.root)
        dialog.title(f"修改记录 - {self.current_table_chinese}")
        dialog.geometry("500x600")
        dialog.transient(self.root)
        dialog.grab_set()

        # 获取表结构
        try:
            self.cursor.execute(f"DESCRIBE {self.current_table_english}")
            columns = self.cursor.fetchall()
        except mysql.connector.Error as err:
            messagebox.showerror("错误", f"获取表结构失败: {err}")
            return

        # 创建输入字段
        entries = {}

        tk.Label(dialog, text=f"修改 {self.current_table_chinese} 的记录",
                 font=("Microsoft YaHei", 12, "bold")).pack(pady=10)

        input_frame = tk.Frame(dialog)
        input_frame.pack(padx=20, pady=10, fill=tk.BOTH, expand=True)

        # 获取表字段的中文名
        column_names_chinese = [self.column_display_names.get(col[0], col[0]) for col in columns]

        # 确定主键列（通常是第一列）
        pk_column = columns[0][0]
        pk_value = values[0]

        for i, col in enumerate(columns):
            col_name = col[0]
            col_type = col[1]
            col_name_chinese = column_names_chinese[i]
            current_value = values[i] if i < len(values) else ""

            tk.Label(input_frame, text=f"{col_name_chinese} ({col_type}):",
                     anchor=tk.W).grid(row=i, column=0, sticky=tk.W, pady=5)

            # 主键不可修改，显示为只读
            if col_name == pk_column:
                tk.Label(input_frame, text=current_value,
                         bg="#f0f0f0", relief=tk.SUNKEN, width=30).grid(
                    row=i, column=1, pady=5, sticky=tk.W + tk.E)
                continue

            # 根据列类型创建不同的输入控件
            if col_name == 'gender':
                var = tk.StringVar(value=current_value if current_value else "男")
                option_frame = tk.Frame(input_frame)
                option_frame.grid(row=i, column=1, pady=5, sticky=tk.W)
                tk.Radiobutton(option_frame, text="男", variable=var, value="男").pack(side=tk.LEFT)
                tk.Radiobutton(option_frame, text="女", variable=var, value="女").pack(side=tk.LEFT)
                entries[col_name] = var
            elif col_name == 'dept_id':
                # 获取科室列表
                self.cursor.execute("SELECT dept_id, dept_name FROM Departments")
                depts = self.cursor.fetchall()
                dept_dict = {f"{dept[1]}": dept[0] for dept in depts}

                # 查找当前值对应的显示文本
                current_display = ""
                for display, dept_id in dept_dict.items():
                    if dept_id == int(current_value) if current_value else False:
                        current_display = display
                        break

                var = tk.StringVar(value=current_display)
                combo = ttk.Combobox(input_frame, textvariable=var,
                                     values=list(dept_dict.keys()), state="readonly")
                combo.grid(row=i, column=1, pady=5, sticky=tk.W + tk.E)
                entries[col_name] = (var, dept_dict)
            elif col_name in ['doc_id', 'pat_id']:
                # 类似处理其他外键
                table_map = {'doc_id': 'Doctors', 'pat_id': 'Patients'}
                self.cursor.execute(f"SELECT {col_name.replace('_id', '')}_id, name FROM {table_map[col_name]}")
                items = self.cursor.fetchall()
                item_dict = {f"{item[1]}": item[0] for item in items}

                current_display = ""
                for display, item_id in item_dict.items():
                    if str(item_id) == current_value if current_value else False:
                        current_display = display
                        break

                var = tk.StringVar(value=current_display)
                combo = ttk.Combobox(input_frame, textvariable=var,
                                     values=list(item_dict.keys()), state="readonly")
                combo.grid(row=i, column=1, pady=5, sticky=tk.W + tk.E)
                entries[col_name] = (var, item_dict)
            else:
                var = tk.StringVar(value=current_value if current_value else "")
                entry = tk.Entry(input_frame, textvariable=var)
                entry.grid(row=i, column=1, pady=5, sticky=tk.W + tk.E)
                entries[col_name] = var

        # 配置网格权重
        input_frame.columnconfigure(1, weight=1)

        # 按钮框架
        button_frame = tk.Frame(dialog)
        button_frame.pack(pady=20)

        btn_submit = tk.Button(button_frame, text="提交修改", font=("Microsoft YaHei", 10),
                               command=lambda: self.submit_update_record(pk_column, pk_value, entries, dialog),
                               bg="#d35400", fg="white", width=15)
        btn_submit.pack(side=tk.LEFT, padx=10)

        btn_cancel = tk.Button(button_frame, text="取消", font=("Microsoft YaHei", 10),
                               command=dialog.destroy,
                               bg="#95a5a6", fg="white", width=15)
        btn_cancel.pack(side=tk.LEFT, padx=10)

    def submit_update_record(self, pk_column, pk_value, entries, dialog):
        """提交修改记录"""
        try:
            # 构建SET子句
            set_clauses = []
            values = []

            for col_name, entry in entries.items():
                if isinstance(entry, tuple):  # 对于有字典映射的字段
                    var, mapping = entry
                    selected = var.get()
                    if selected and selected in mapping:
                        value = mapping[selected]
                        set_clauses.append(f"{col_name} = %s")
                        values.append(value)
                elif hasattr(entry, 'get'):  # 对于StringVar等
                    value = entry.get()
                    set_clauses.append(f"{col_name} = %s")
                    values.append(value)

            if not set_clauses:
                messagebox.showwarning("输入错误", "没有可修改的字段")
                return

            # 添加主键值
            values.append(pk_value)

            # 构建SQL语句
            set_clause = ', '.join(set_clauses)
            sql = f"UPDATE {self.current_table_english} SET {set_clause} WHERE {pk_column} = %s"

            # 执行更新
            self.cursor.execute(sql, tuple(values))
            self.conn.commit()

            messagebox.showinfo("成功", "记录修改成功！")
            dialog.destroy()
            self.refresh_data()

        except mysql.connector.Error as err:
            messagebox.showerror("数据库错误", f"修改记录失败: {err}")
            self.conn.rollback()

    def delete_record(self):
        """删除记录"""
        if not hasattr(self, 'current_table_chinese'):
            messagebox.showwarning("操作错误", "请先选择一个表格")
            return

        # 获取选中的记录
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("选择错误", "请先选择要删除的记录")
            return

        # 获取当前记录的值
        values = self.tree.item(selected[0], 'values')

        # 获取表字段的中文名
        try:
            self.cursor.execute(f"DESCRIBE {self.current_table_english}")
            columns = self.cursor.fetchall()
            column_names_chinese = [self.column_display_names.get(col[0], col[0]) for col in columns]

            # 构建显示信息
            display_info = []
            for i, (chi_name, value) in enumerate(zip(column_names_chinese, values)):
                display_info.append(f"{chi_name}: {value}")

            display_text = "\n".join(display_info)

        except mysql.connector.Error as err:
            display_text = str(values)

        # 确认删除
        response = messagebox.askyesno("确认删除",
                                       f"确定要删除这条记录吗？\n\n{display_text}")

        if response:
            try:
                # 获取表结构以确定主键列
                self.cursor.execute(f"DESCRIBE {self.current_table_english}")
                columns = self.cursor.fetchall()
                pk_column = columns[0][0]
                pk_value = values[0]

                # 执行删除
                sql = f"DELETE FROM {self.current_table_english} WHERE {pk_column} = %s"
                self.cursor.execute(sql, (pk_value,))
                self.conn.commit()

                messagebox.showinfo("成功", "记录删除成功！")
                self.refresh_data()

            except mysql.connector.Error as err:
                messagebox.showerror("数据库错误", f"删除记录失败: {err}")
                self.conn.rollback()

    def refresh_data(self):
        """刷新当前表格数据"""
        if hasattr(self, 'current_table_chinese'):
            self.show_table_data(self.current_table_chinese)

    def on_closing(self):
        """关闭窗口时断开数据库连接"""
        if hasattr(self, 'conn') and self.conn.is_connected():
            self.cursor.close()
            self.conn.close()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = HospitalDBMS(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()