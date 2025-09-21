import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
from datetime import datetime

class View:
    def __init__(self, root):
        self.root = root
        self.root.title("Job Fair Management System")
        self.root.geometry("1200x800")
        self.current_user = None
        
        # สร้าง main frame
        self.main_frame = ttk.Frame(root)
        self.main_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        # สร้าง status bar
        self.status_bar = ttk.Label(root, text="ยินดีต้อนรับสู่ระบบ Job Fair", relief='sunken')
        self.status_bar.pack(side='bottom', fill='x')
        
        # สร้าง menu bar
        self.create_menu()
        
        # สร้าง Notebook สำหรับแท็บ
        self.notebook = ttk.Notebook(self.main_frame)
        self.notebook.pack(fill='both', expand=True)

    def create_menu(self):
        """สร้าง menu bar"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="ไฟล์", menu=file_menu)
        file_menu.add_command(label="สำรองข้อมูล", command=self.backup_data)
        file_menu.add_command(label="ส่งออกข้อมูล", command=self.export_data)
        file_menu.add_separator()
        file_menu.add_command(label="ออกจากระบบ", command=self.logout)
        file_menu.add_command(label="ปิดโปรแกรม", command=self.root.quit)
        
        # Tools menu
        tools_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="เ도구", menu=tools_menu)
        tools_menu.add_command(label="รีเฟรชข้อมูล", command=self.refresh_all_data)

    def set_status(self, message):
        """อัพเดทข้อความใน status bar"""
        self.status_bar.config(text=f"{datetime.now().strftime('%H:%M:%S')} - {message}")

    def show_login(self, controller):
        """แสดงหน้าล็อกอิน"""
        login_window = tk.Toplevel(self.root)
        login_window.title("เข้าสู่ระบบ")
        login_window.geometry("400x250")
        login_window.grab_set()  # Modal dialog
        login_window.resizable(False, False)
        
        # Center the window
        login_window.transient(self.root)
        
        # Create login frame
        login_frame = ttk.LabelFrame(login_window, text="เข้าสู่ระบบ", padding=20)
        login_frame.pack(fill='both', expand=True, padx=20, pady=20)

        tk.Label(login_frame, text="อีเมล:", font=('Arial', 10)).pack(pady=5)
        email_entry = tk.Entry(login_frame, width=30, font=('Arial', 10))
        email_entry.pack(pady=5)
        email_entry.focus()

        tk.Label(login_frame, text="บทบาท:", font=('Arial', 10)).pack(pady=5)
        role_var = tk.StringVar(value="candidate")
        role_frame = tk.Frame(login_frame)
        role_frame.pack(pady=5)
        tk.Radiobutton(role_frame, text="ผู้สมัคร", variable=role_var, value="candidate", 
                      font=('Arial', 10)).pack(side='left', padx=10)
        tk.Radiobutton(role_frame, text="แอดมิน", variable=role_var, value="admin", 
                      font=('Arial', 10)).pack(side='left', padx=10)

        def login():
            email = email_entry.get().strip()
            role = role_var.get()
            if controller.login(email, role):
                login_window.destroy()
            else:
                messagebox.showerror("ข้อผิดพลาด", "อีเมลหรือบทบาทไม่ถูกต้อง")

        def on_enter(event):
            login()

        # Bind Enter key
        login_window.bind('<Return>', on_enter)
        
        button_frame = tk.Frame(login_frame)
        button_frame.pack(pady=15)
        
        login_btn = tk.Button(button_frame, text="เข้าสู่ระบบ", command=login, 
                             bg='#4CAF50', fg='white', font=('Arial', 10), width=15)
        login_btn.pack(side='left', padx=5)
        
        cancel_btn = tk.Button(button_frame, text="ยกเลิก", command=login_window.destroy,
                              font=('Arial', 10), width=15)
        cancel_btn.pack(side='left', padx=5)

        # Sample accounts info
        info_frame = ttk.LabelFrame(login_frame, text="ตัวอย่างบัญชี")
        info_frame.pack(fill='x', pady=10)
        tk.Label(info_frame, text="Admin: admin@jobfair.com", font=('Arial', 8)).pack()
        tk.Label(info_frame, text="Candidate: somchai@email.com", font=('Arial', 8)).pack()

    def setup_admin_view(self, controller):
        """สร้างหน้าสำหรับแอดมิน"""
        # Clear existing tabs
        for tab in self.notebook.tabs():
            self.notebook.forget(tab)

        self.set_status(f"เข้าสู่ระบบในฐานะ: แอดมิน")

        # แท็บรายชื่อผู้สมัคร
        candidates_frame = ttk.Frame(self.notebook)
        self.notebook.add(candidates_frame, text="📋 รายชื่อผู้สมัคร")
        
        # Search frame
        search_frame = ttk.LabelFrame(candidates_frame, text="ค้นหา")
        search_frame.pack(fill='x', padx=10, pady=5)
        
        tk.Label(search_frame, text="ค้นหาชื่อ:").pack(side='left', padx=5)
        self.candidate_search_var = tk.StringVar()
        self.candidate_search_var.trace('w', lambda *args: controller.filter_candidates())
        search_entry = tk.Entry(search_frame, textvariable=self.candidate_search_var, width=30)
        search_entry.pack(side='left', padx=5)
        
        # Treeview สำหรับรายชื่อผู้สมัคร
        tree_frame = ttk.Frame(candidates_frame)
        tree_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        self.candidates_tree = ttk.Treeview(tree_frame, columns=('id', 'name', 'email'), show='headings', height=15)
        self.candidates_tree.heading('id', text='รหัส')
        self.candidates_tree.heading('name', text='ชื่อ-นามสกุล')
        self.candidates_tree.heading('email', text='อีเมล')
        
        self.candidates_tree.column('id', width=100)
        self.candidates_tree.column('name', width=200)
        self.candidates_tree.column('email', width=250)
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=self.candidates_tree.yview)
        h_scrollbar = ttk.Scrollbar(tree_frame, orient='horizontal', command=self.candidates_tree.xview)
        self.candidates_tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        self.candidates_tree.pack(side='left', fill='both', expand=True)
        v_scrollbar.pack(side='right', fill='y')
        h_scrollbar.pack(side='bottom', fill='x')

        # ปุ่มควบคุม
        btn_frame1 = tk.Frame(candidates_frame)
        btn_frame1.pack(pady=10)
        
        tk.Button(btn_frame1, text="ดูรายละเอียด", command=lambda: controller.show_candidate_detail(),
                 bg='#2196F3', fg='white', font=('Arial', 10)).pack(side='left', padx=5)
        
        tk.Button(btn_frame1, text="เพิ่มผู้สมัคร", command=lambda: controller.show_add_candidate_dialog(),
                 bg='#4CAF50', fg='white', font=('Arial', 10)).pack(side='left', padx=5)

        # แท็บตำแหน่งงานที่เปิด
        jobs_frame = ttk.Frame(self.notebook)
        self.notebook.add(jobs_frame, text="💼 ตำแหน่งงาน")
        
        # Controls frame
        controls_frame = ttk.LabelFrame(jobs_frame, text="ตัวควบคุม")
        controls_frame.pack(fill='x', padx=10, pady=5)
        
        # Sort options
        sort_frame = tk.Frame(controls_frame)
        sort_frame.pack(side='left', padx=10, pady=5)
        tk.Label(sort_frame, text="เรียงตาม:").pack(side='left')
        self.job_sort_var = tk.StringVar(value="title")
        tk.Radiobutton(sort_frame, text="ตำแหน่ง", variable=self.job_sort_var, 
                      value="title", command=lambda: controller.refresh_jobs()).pack(side='left')
        tk.Radiobutton(sort_frame, text="บริษัท", variable=self.job_sort_var, 
                      value="company", command=lambda: controller.refresh_jobs()).pack(side='left')
        tk.Radiobutton(sort_frame, text="วันสุดท้าย", variable=self.job_sort_var, 
                      value="deadline", command=lambda: controller.refresh_jobs()).pack(side='left')

        # Status filter
        status_frame = tk.Frame(controls_frame)
        status_frame.pack(side='left', padx=20, pady=5)
        tk.Label(status_frame, text="สถานะ:").pack(side='left')
        self.job_status_var = tk.StringVar(value="all")
        tk.Radiobutton(status_frame, text="ทั้งหมด", variable=self.job_status_var, 
                      value="all", command=lambda: controller.refresh_jobs()).pack(side='left')
        tk.Radiobutton(status_frame, text="เปิด", variable=self.job_status_var, 
                      value="open", command=lambda: controller.refresh_jobs()).pack(side='left')
        tk.Radiobutton(status_frame, text="ปิด", variable=self.job_status_var, 
                      value="closed", command=lambda: controller.refresh_jobs()).pack(side='left')
        
        # Treeview สำหรับตำแหน่งงาน
        jobs_tree_frame = ttk.Frame(jobs_frame)
        jobs_tree_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        self.jobs_tree = ttk.Treeview(jobs_tree_frame, 
                                     columns=('id', 'title', 'company', 'deadline', 'status', 'applicants'), 
                                     show='headings', height=15)
        self.jobs_tree.heading('id', text='รหัส')
        self.jobs_tree.heading('title', text='ตำแหน่ง')
        self.jobs_tree.heading('company', text='บริษัท')
        self.jobs_tree.heading('deadline', text='วันสุดท้าย')
        self.jobs_tree.heading('status', text='สถานะ')
        self.jobs_tree.heading('applicants', text='ผู้สมัคร')
        
        self.jobs_tree.column('id', width=80)
        self.jobs_tree.column('title', width=200)
        self.jobs_tree.column('company', width=150)
        self.jobs_tree.column('deadline', width=100)
        self.jobs_tree.column('status', width=70)
        self.jobs_tree.column('applicants', width=70)

        # Scrollbars for jobs
        v_scrollbar2 = ttk.Scrollbar(jobs_tree_frame, orient='vertical', command=self.jobs_tree.yview)
        h_scrollbar2 = ttk.Scrollbar(jobs_tree_frame, orient='horizontal', command=self.jobs_tree.xview)
        self.jobs_tree.configure(yscrollcommand=v_scrollbar2.set, xscrollcommand=h_scrollbar2.set)
        
        self.jobs_tree.pack(side='left', fill='both', expand=True)
        v_scrollbar2.pack(side='right', fill='y')
        h_scrollbar2.pack(side='bottom', fill='x')

        # Job control buttons
        job_btn_frame = tk.Frame(jobs_frame)
        job_btn_frame.pack(pady=10)
        
        tk.Button(job_btn_frame, text="ดูผู้สมัคร", command=lambda: controller.show_job_applicants(),
                 bg='#2196F3', fg='white', font=('Arial', 10)).pack(side='left', padx=5)
        
        tk.Button(job_btn_frame, text="เพิ่มตำแหน่ง", command=lambda: controller.show_add_job_dialog(),
                 bg='#4CAF50', fg='white', font=('Arial', 10)).pack(side='left', padx=5)
        
        tk.Button(job_btn_frame, text="เปิด/ปิดรับสมัคร", command=lambda: controller.toggle_job_status(),
                 bg='#FF9800', fg='white', font=('Arial', 10)).pack(side='left', padx=5)

        # แท็บสถิติ
        stats_frame = ttk.Frame(self.notebook)
        self.notebook.add(stats_frame, text="📊 สถิติ")
        
        self.stats_text = tk.Text(stats_frame, font=('Arial', 12), wrap='word')
        stats_scrollbar = ttk.Scrollbar(stats_frame, orient='vertical', command=self.stats_text.yview)
        self.stats_text.configure(yscrollcommand=stats_scrollbar.set)
        
        self.stats_text.pack(side='left', fill='both', expand=True, padx=10, pady=10)
        stats_scrollbar.pack(side='right', fill='y', padx=(0,10), pady=10)

        tk.Button(stats_frame, text="รีเฟรชสถิติ", command=lambda: controller.refresh_statistics(),
                 bg='#9C27B0', fg='white', font=('Arial', 10)).pack(pady=10)

    def setup_candidate_view(self, controller):
        """สร้างหน้าสำหรับผู้สมัคร"""
        # Clear existing tabs
        for tab in self.notebook.tabs():
            self.notebook.forget(tab)

        self.set_status(f"เข้าสู่ระบบในฐานะ: ผู้สมัคร")

        # แท็บตำแหน่งงานที่เปิด
        jobs_frame = ttk.Frame(self.notebook)
        self.notebook.add(jobs_frame, text="💼 ตำแหน่งงานที่เปิด")
        
        # Search and filter frame
        filter_frame = ttk.LabelFrame(jobs_frame, text="ค้นหาและกรอง")
        filter_frame.pack(fill='x', padx=10, pady=5)
        
        # Search
        search_frame = tk.Frame(filter_frame)
        search_frame.pack(side='left', padx=10, pady=5)
        tk.Label(search_frame, text="ค้นหา:").pack(side='left')
        self.job_search_var = tk.StringVar()
        self.job_search_var.trace('w', lambda *args: controller.filter_jobs())
        search_entry = tk.Entry(search_frame, textvariable=self.job_search_var, width=20)
        search_entry.pack(side='left', padx=5)
        
        # Sort options
        sort_frame = tk.Frame(filter_frame)
        sort_frame.pack(side='left', padx=20, pady=5)
        tk.Label(sort_frame, text="เรียงตาม:").pack(side='left')
        self.job_sort_var = tk.StringVar(value="title")
        tk.Radiobutton(sort_frame, text="ตำแหน่ง", variable=self.job_sort_var, 
                      value="title", command=lambda: controller.refresh_jobs()).pack(side='left')
        tk.Radiobutton(sort_frame, text="บริษัท", variable=self.job_sort_var, 
                      value="company", command=lambda: controller.refresh_jobs()).pack(side='left')
        tk.Radiobutton(sort_frame, text="วันสุดท้าย", variable=self.job_sort_var, 
                      value="deadline", command=lambda: controller.refresh_jobs()).pack(side='left')
        
        # Treeview สำหรับตำแหน่งงาน
        jobs_tree_frame = ttk.Frame(jobs_frame)
        jobs_tree_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        self.jobs_tree = ttk.Treeview(jobs_tree_frame, 
                                     columns=('id', 'title', 'company', 'deadline', 'description'), 
                                     show='headings', height=12)
        self.jobs_tree.heading('id', text='รหัส')
        self.jobs_tree.heading('title', text='ตำแหน่ง')
        self.jobs_tree.heading('company', text='บริษัท')
        self.jobs_tree.heading('deadline', text='วันสุดท้าย')
        self.jobs_tree.heading('description', text='รายละเอียด')
        
        self.jobs_tree.column('id', width=80)
        self.jobs_tree.column('title', width=180)
        self.jobs_tree.column('company', width=150)
        self.jobs_tree.column('deadline', width=100)
        self.jobs_tree.column('description', width=300)

        # Scrollbars
        v_scrollbar3 = ttk.Scrollbar(jobs_tree_frame, orient='vertical', command=self.jobs_tree.yview)
        h_scrollbar3 = ttk.Scrollbar(jobs_tree_frame, orient='horizontal', command=self.jobs_tree.xview)
        self.jobs_tree.configure(yscrollcommand=v_scrollbar3.set, xscrollcommand=h_scrollbar3.set)
        
        self.jobs_tree.pack(side='left', fill='both', expand=True)
        v_scrollbar3.pack(side='right', fill='y')
        h_scrollbar3.pack(side='bottom', fill='x')

        # Action buttons
        action_frame = tk.Frame(jobs_frame)
        action_frame.pack(pady=10)
        
        tk.Button(action_frame, text="ดูรายละเอียดงาน", command=lambda: controller.show_job_detail(),
                 bg='#2196F3', fg='white', font=('Arial', 10), width=15).pack(side='left', padx=5)
        
        tk.Button(action_frame, text="สมัครงาน", command=lambda: controller.apply_job(),
                 bg='#4CAF50', fg='white', font=('Arial', 10), width=15).pack(side='left', padx=5)

        # แท็บใบสมัครของฉัน
        my_apps_frame = ttk.Frame(self.notebook)
        self.notebook.add(my_apps_frame, text="📄 ใบสมัครของฉัน")
        
        # Summary frame
        summary_frame = ttk.LabelFrame(my_apps_frame, text="สรุป")
        summary_frame.pack(fill='x', padx=10, pady=5)
        
        self.summary_label = tk.Label(summary_frame, text="กำลังโหลด...", font=('Arial', 12))
        self.summary_label.pack(pady=10)
        
        # Treeview สำหรับใบสมัครของผู้ใช้
        apps_tree_frame = ttk.Frame(my_apps_frame)
        apps_tree_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        self.my_apps_tree = ttk.Treeview(apps_tree_frame, 
                                        columns=('job_id', 'title', 'company', 'app_date', 'deadline', 'status'), 
                                        show='headings', height=12)
        self.my_apps_tree.heading('job_id', text='รหัสงาน')
        self.my_apps_tree.heading('title', text='ตำแหน่ง')
        self.my_apps_tree.heading('company', text='บริษัท')
        self.my_apps_tree.heading('app_date', text='วันที่สมัคร')
        self.my_apps_tree.heading('deadline', text='วันสุดท้าย')
        self.my_apps_tree.heading('status', text='สถานะ')
        
        self.my_apps_tree.column('job_id', width=80)
        self.my_apps_tree.column('title', width=180)
        self.my_apps_tree.column('company', width=150)
        self.my_apps_tree.column('app_date', width=100)
        self.my_apps_tree.column('deadline', width=100)
        self.my_apps_tree.column('status', width=70)

        # Scrollbars
        v_scrollbar4 = ttk.Scrollbar(apps_tree_frame, orient='vertical', command=self.my_apps_tree.yview)
        h_scrollbar4 = ttk.Scrollbar(apps_tree_frame, orient='horizontal', command=self.my_apps_tree.xview)
        self.my_apps_tree.configure(yscrollcommand=v_scrollbar4.set, xscrollcommand=h_scrollbar4.set)
        
        self.my_apps_tree.pack(side='left', fill='both', expand=True)
        v_scrollbar4.pack(side='right', fill='y')
        h_scrollbar4.pack(side='bottom', fill='x')

    def show_add_candidate_dialog(self, controller):
        """แสดงฟอร์มเพิ่มผู้สมัคร"""
        dialog = tk.Toplevel(self.root)
        dialog.title("เพิ่มผู้สมัครใหม่")
        dialog.geometry("400x300")
        dialog.grab_set()
        
        # Form fields
        tk.Label(dialog, text="รหัสผู้สมัคร (8 หลัก):").pack(pady=5)
        id_entry = tk.Entry(dialog, width=30)
        id_entry.pack(pady=5)
        
        tk.Label(dialog, text="ชื่อ:").pack(pady=5)
        fname_entry = tk.Entry(dialog, width=30)
        fname_entry.pack(pady=5)
        
        tk.Label(dialog, text="นามสกุล:").pack(pady=5)
        lname_entry = tk.Entry(dialog, width=30)
        lname_entry.pack(pady=5)
        
        tk.Label(dialog, text="อีเมล:").pack(pady=5)
        email_entry = tk.Entry(dialog, width=30)
        email_entry.pack(pady=5)
        
        def save_candidate():
            success, message = controller.add_candidate(
                id_entry.get(), fname_entry.get(), 
                lname_entry.get(), email_entry.get()
            )
            if success:
                messagebox.showinfo("สำเร็จ", message)
                dialog.destroy()
                controller.refresh_candidates()
            else:
                messagebox.showerror("ข้อผิดพลาด", message)
        
        tk.Button(dialog, text="บันทึก", command=save_candidate, 
                 bg='#4CAF50', fg='white').pack(pady=20)

    def show_add_job_dialog(self, controller):
        """แสดงฟอร์มเพิ่มตำแหน่งงาน"""
        dialog = tk.Toplevel(self.root)
        dialog.title("เพิ่มตำแหน่งงานใหม่")
        dialog.geometry("500x400")
        dialog.grab_set()
        
        tk.Label(dialog, text="รหัสตำแหน่ง (8 หลัก):").pack(pady=5)
        id_entry = tk.Entry(dialog, width=40)
        id_entry.pack(pady=5)
        
        tk.Label(dialog, text="ชื่อตำแหน่ง:").pack(pady=5)
        title_entry = tk.Entry(dialog, width=40)
        title_entry.pack(pady=5)
        
        tk.Label(dialog, text="รายละเอียด:").pack(pady=5)
        desc_text = tk.Text(dialog, width=40, height=5)
        desc_text.pack(pady=5)
        
        tk.Label(dialog, text="บริษัท:").pack(pady=5)
        company_var = tk.StringVar()
        company_combo = ttk.Combobox(dialog, textvariable=company_var, width=37)
        companies = controller.model.get_companies()
        company_combo['values'] = [f"{c['company_id']} - {c['company_name']}" for c in companies]
        company_combo.pack(pady=5)
        
        tk.Label(dialog, text="วันปิดรับสมัคร (YYYY-MM-DD):").pack(pady=5)
        deadline_entry = tk.Entry(dialog, width=40)
        deadline_entry.pack(pady=5)
        
        def save_job():
            company_selection = company_var.get()
            if not company_selection:
                messagebox.showerror("ข้อผิดพลาด", "กรุณาเลือกบริษัท")
                return
            
            company_id = company_selection.split(' - ')[0]
            success, message = controller.add_job(
                id_entry.get(), title_entry.get(), 
                desc_text.get('1.0', 'end-1c'), company_id, deadline_entry.get()
            )
            if success:
                messagebox.showinfo("สำเร็จ", message)
                dialog.destroy()
                controller.refresh_jobs()
            else:
                messagebox.showerror("ข้อผิดพลาด", message)
        
        tk.Button(dialog, text="บันทึก", command=save_job, 
                 bg='#4CAF50', fg='white').pack(pady=20)

    # Dialog and utility methods
    def backup_data(self):
        """เรียกใช้ backup จาก controller"""
        if hasattr(self, 'controller'):
            self.controller.backup_data()

    def export_data(self):
        """เรียกใช้ export จาก controller"""
        if hasattr(self, 'controller'):
            self.controller.export_data()

    def logout(self):
        """ออกจากระบบ"""
        if hasattr(self, 'controller'):
            self.controller.logout()

    def refresh_all_data(self):
        """รีเฟรชข้อมูลทั้งหมด"""
        if hasattr(self, 'controller'):
            self.controller.refresh_all_data()

    def show_message(self, title, message):
        """แสดงข้อความ"""
        messagebox.showinfo(title, message)
        self.set_status(message)

    def show_error(self, title, message):
        """แสดงข้อความผิดพลาด"""
        messagebox.showerror(title, message)
        self.set_status(f"ข้อผิดพลาด: {message}")

    def show_confirmation(self, title, message):
        """แสดงข้อความยืนยัน"""
        return messagebox.askyesno(title, message)

    def get_input(self, title, prompt, initialvalue=""):
        """รับข้อมูลจากผู้ใช้"""
        return simpledialog.askstring(title, prompt, initialvalue=initialvalue)