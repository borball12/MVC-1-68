import tkinter as tk
from datetime import datetime
import os

from model import Model
from view import View

class Controller:
    def __init__(self):
        self.root = tk.Tk()
        self.model = Model()
        self.view = View(self.root)
        self.view.controller = self  # เชื่อม reference
        self.current_user = None
        
        # แสดงหน้าล็อกอิน
        self.root.after(100, lambda: self.view.show_login(self))

    def login(self, email, role):
        """ล็อกอิน"""
        if not self.model.validate_email(email):
            self.view.show_error("ข้อผิดพลาด", "รูปแบบอีเมลไม่ถูกต้อง")
            return False

        user = self.model.authenticate(email, role)
        if user:
            self.current_user = user
            self.view.current_user = user
            
            if role == 'admin':
                self.view.setup_admin_view(self)
                self.refresh_candidates()
                self.refresh_jobs()
                self.refresh_statistics()
            else:
                self.view.setup_candidate_view(self)
                self.refresh_jobs()
                self.refresh_my_applications()
            
            self.view.set_status(f"เข้าสู่ระบบสำเร็จ: {user['first_name']} {user['last_name']}")
            return True
        return False

    def logout(self):
        """ออกจากระบบ"""
        self.current_user = None
        self.view.current_user = None
        
        # Clear all tabs
        for tab in self.view.notebook.tabs():
            self.view.notebook.forget(tab)
        
        self.view.set_status("ออกจากระบบแล้ว")
        self.view.show_login(self)

    def refresh_candidates(self):
        """รีเฟรชรายชื่อผู้สมัคร"""
        if hasattr(self.view, 'candidates_tree'):
            # ลบข้อมูลเก่า
            for item in self.view.candidates_tree.get_children():
                self.view.candidates_tree.delete(item)

            # เพิ่มข้อมูลใหม่
            candidates = self.model.get_candidate_users()
            # เรียงตามชื่อ
            candidates.sort(key=lambda x: x['first_name'])
            
            for candidate in candidates:
                name = f"{candidate['first_name']} {candidate['last_name']}"
                self.view.candidates_tree.insert('', 'end', values=(
                    candidate['candidate_id'], name, candidate['email']
                ))
            
            self.view.set_status(f"โหลดข้อมูลผู้สมัคร {len(candidates)} คน")

    def filter_candidates(self):
        """กรองรายชื่อผู้สมัคร"""
        if hasattr(self.view, 'candidates_tree') and hasattr(self.view, 'candidate_search_var'):
            search_term = self.view.candidate_search_var.get().lower()
            
            # ลบข้อมูลเก่า
            for item in self.view.candidates_tree.get_children():
                self.view.candidates_tree.delete(item)

            candidates = self.model.get_candidate_users()
            filtered_candidates = []
            
            for candidate in candidates:
                name = f"{candidate['first_name']} {candidate['last_name']}"
                if (search_term in name.lower() or 
                    search_term in candidate['email'].lower() or
                    search_term in candidate['candidate_id']):
                    filtered_candidates.append(candidate)
            
            # เรียงและแสดงผล
            filtered_candidates.sort(key=lambda x: x['first_name'])
            for candidate in filtered_candidates:
                name = f"{candidate['first_name']} {candidate['last_name']}"
                self.view.candidates_tree.insert('', 'end', values=(
                    candidate['candidate_id'], name, candidate['email']
                ))

    def refresh_jobs(self):
        """รีเฟรชรายชื่อตำแหน่งงาน"""
        if hasattr(self.view, 'jobs_tree'):
            # ลบข้อมูลเก่า
            for item in self.view.jobs_tree.get_children():
                self.view.jobs_tree.delete(item)

            # ดึงข้อมูล
            if self.current_user['role'] == 'admin':
                # Admin เห็นทุกงาน
                if hasattr(self.view, 'job_status_var'):
                    status_filter = self.view.job_status_var.get()
                    if status_filter == 'all':
                        jobs = self.model.get_jobs()
                    else:
                        jobs = [j for j in self.model.get_jobs() if j['status'] == status_filter]
                else:
                    jobs = self.model.get_jobs()
            else:
                # Candidate เห็นเฉพาะงานเปิด
                jobs = self.model.get_open_jobs()
                
            companies = self.model.get_companies()
            
            # เชื่อมต่อข้อมูลบริษัท
            job_list = []
            for job in jobs:
                company = next((c for c in companies if c['company_id'] == job['company_id']), None)
                company_name = company['company_name'] if company else 'Unknown'
                
                job_data = {
                    'id': job['job_id'],
                    'title': job['job_title'],
                    'company': company_name,
                    'deadline': job['deadline'],
                    'status': job['status'],
                    'description': job['description']
                }
                
                # เพิ่มจำนวนผู้สมัครสำหรับแอดมิน
                if self.current_user['role'] == 'admin':
                    applicant_count = self.model.get_job_application_count(job['job_id'])
                    job_data['applicants'] = applicant_count
                
                job_list.append(job_data)

            # กรองตามคำค้นหา (สำหรับ candidate)
            if hasattr(self.view, 'job_search_var') and self.view.job_search_var.get():
                search_term = self.view.job_search_var.get().lower()
                job_list = [job for job in job_list if 
                           search_term in job['title'].lower() or 
                           search_term in job['company'].lower() or
                           search_term in job['description'].lower()]

            # เรียงลำดับ
            sort_key = self.view.job_sort_var.get()
            if sort_key == 'title':
                job_list.sort(key=lambda x: x['title'])
            elif sort_key == 'company':
                job_list.sort(key=lambda x: x['company'])
            elif sort_key == 'deadline':
                job_list.sort(key=lambda x: x['deadline'])

            # เพิ่มข้อมูลใน Tree
            for job in job_list:
                if self.current_user['role'] == 'admin':
                    values = (job['id'], job['title'], job['company'], 
                             job['deadline'], job['status'], job['applicants'])
                else:
                    desc_short = job['description'][:50] + ('...' if len(job['description']) > 50 else '')
                    values = (job['id'], job['title'], job['company'], 
                             job['deadline'], desc_short)
                self.view.jobs_tree.insert('', 'end', values=values)
            
            self.view.set_status(f"โหลดข้อมูลตำแหน่งงาน {len(job_list)} ตำแหน่ง")

    def filter_jobs(self):
        """กรองตำแหน่งงาน (สำหรับ candidate)"""
        self.refresh_jobs()

    def refresh_my_applications(self):
        """รีเฟรชใบสมัครของผู้ใช้"""
        if hasattr(self.view, 'my_apps_tree') and self.current_user:
            # ลบข้อมูลเก่า
            for item in self.view.my_apps_tree.get_children():
                self.view.my_apps_tree.delete(item)

            # ดึงใบสมัครของผู้ใช้
            applications = self.model.get_candidate_applications(self.current_user['candidate_id'])
            
            # เรียงตามวันที่สมัคร
            applications.sort(key=lambda x: x['application_date'], reverse=True)
            
            for app in applications:
                # กำหนดสีตามสถานะ
                status_color = 'green' if app['status'] == 'open' else 'red'
                
                item = self.view.my_apps_tree.insert('', 'end', values=(
                    app['job_id'], app['job_title'], app['company_name'], 
                    app['application_date'], app['deadline'], app['status']
                ))
                
                # เปลี่ยนสีตามสถานะ
                if app['status'] == 'closed':
                    self.view.my_apps_tree.set(item, 'status', 'ปิดแล้ว')
                else:
                    self.view.my_apps_tree.set(item, 'status', 'เปิด')

            # อัพเดทสรุป
            if hasattr(self.view, 'summary_label'):
                total_apps = len(applications)
                open_apps = len([a for a in applications if a['status'] == 'open'])
                closed_apps = total_apps - open_apps
                
                summary_text = f"ใบสมัครทั้งหมด: {total_apps} | เปิดรับสมัคร: {open_apps} | ปิดแล้ว: {closed_apps}"
                self.view.summary_label.config(text=summary_text)
            
            self.view.set_status(f"โหลดใบสมัครของคุณ {len(applications)} รายการ")

    def refresh_statistics(self):
        """รีเฟรชสถิติ (สำหรับแอดมิน)"""
        if hasattr(self.view, 'stats_text') and self.current_user and self.current_user['role'] == 'admin':
            # ลบข้อมูลเก่า
            self.view.stats_text.delete('1.0', 'end')
            
            # คำนวณสถิติ
            companies = self.model.get_companies()
            jobs = self.model.get_jobs()
            candidates = self.model.get_candidate_users()
            applications = self.model.get_applications()
            
            open_jobs = [j for j in jobs if j['status'] == 'open']
            closed_jobs = [j for j in jobs if j['status'] == 'closed']
            
            # สถิติทั่วไป
            stats_text = f"""=== สถิติระบบ Job Fair ===
อัพเดทล่าสุด: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

📊 ข้อมูลทั่วไป:
- จำนวนบริษัท: {len(companies)} บริษัท
- จำนวนตำแหน่งงาน: {len(jobs)} ตำแหน่ง
  • เปิดรับสมัคร: {len(open_jobs)} ตำแหน่ง
  • ปิดรับสมัคร: {len(closed_jobs)} ตำแหน่ง
- จำนวนผู้สมัคร: {len(candidates)} คน
- จำนวนใบสมัครทั้งหมด: {len(applications)} ใบ

📈 สถิติตำแหน่งงานยอดนิยม:
"""            
            # นับจำนวนผู้สมัครต่อตำแหน่ง
            job_stats = {}
            for job in jobs:
                count = self.model.get_job_application_count(job['job_id'])
                company = next((c for c in companies if c['company_id'] == job['company_id']), None)
                company_name = company['company_name'] if company else 'Unknown'
                job_stats[job['job_title']] = {
                    'count': count,
                    'company': company_name,
                    'status': job['status']
                }
            
            # เรียงตามจำนวนผู้สมัคร
            sorted_jobs = sorted(job_stats.items(), key=lambda x: x[1]['count'], reverse=True)
            
            for i, (job_title, stats) in enumerate(sorted_jobs[:10], 1):
                status_icon = "🟢" if stats['status'] == 'open' else "🔴"
                stats_text += f"{i:2d}. {job_title} ({stats['company']}) - {stats['count']} คน {status_icon}\n"
            
            stats_text += f"""
👥 สถิติบริษัท:
"""
            
            # นับจำนวนผู้สมัครต่อบริษัท
            company_stats = {}
            for company in companies:
                company_jobs = [j for j in jobs if j['company_id'] == company['company_id']]
                total_applicants = sum(self.model.get_job_application_count(j['job_id']) for j in company_jobs)
                company_stats[company['company_name']] = {
                    'jobs': len(company_jobs),
                    'applicants': total_applicants
                }
            
            # เรียงตามจำนวนผู้สมัคร
            sorted_companies = sorted(company_stats.items(), key=lambda x: x[1]['applicants'], reverse=True)
            
            for i, (company_name, stats) in enumerate(sorted_companies, 1):
                stats_text += f"{i}. {company_name}: {stats['jobs']} ตำแหน่ง, {stats['applicants']} ผู้สมัคร\n"
            
            # สถิติผู้สมัครที่ active ที่สุด
            stats_text += f"""
🏆 ผู้สมัครที่สมัครมากที่สุด:
"""
            
            candidate_stats = {}
            for app in applications:
                candidate_id = app['candidate_id']
                if candidate_id not in candidate_stats:
                    candidate = next((c for c in candidates if c['candidate_id'] == candidate_id), None)
                    if candidate:
                        candidate_stats[candidate_id] = {
                            'name': f"{candidate['first_name']} {candidate['last_name']}",
                            'count': 0
                        }
                candidate_stats[candidate_id]['count'] += 1
            
            sorted_candidates = sorted(candidate_stats.items(), key=lambda x: x[1]['count'], reverse=True)
            
            for i, (candidate_id, stats) in enumerate(sorted_candidates[:5], 1):
                stats_text += f"{i}. {stats['name']}: {stats['count']} ใบสมัคร\n"
            
            # แสดงผลในหน้าจอ
            self.view.stats_text.insert('1.0', stats_text)
            self.view.set_status("รีเฟรชสถิติเสร็จสิ้น")

    def refresh_all_data(self):
        """รีเฟรชข้อมูลทั้งหมด"""
        if self.current_user:
            if self.current_user['role'] == 'admin':
                self.refresh_candidates()
                self.refresh_jobs()
                self.refresh_statistics()
            else:
                self.refresh_jobs()
                self.refresh_my_applications()
            self.view.show_message("สำเร็จ", "รีเฟรชข้อมูลทั้งหมดเสร็จสิ้น")

    def show_candidate_detail(self):
        """แสดงรายละเอียดผู้สมัคร"""
        if not hasattr(self.view, 'candidates_tree'):
            self.view.show_error("ข้อผิดพลาด", "ไม่พบตาราง candidates")
            return

        selection = self.view.candidates_tree.selection()
        if not selection:
            self.view.show_error("ข้อผิดพลาด", "กรุณาเลือกผู้สมัครจากรายการ")
            return

        item = self.view.candidates_tree.item(selection[0])
        candidate_id = str(item['values'][0])  # แปลงเป็น string
        
        # หาข้อมูลผู้สมัคร
        candidates = self.model.get_candidates()
        candidate = None
        for c in candidates:
            if c['candidate_id'] == candidate_id:
                candidate = c
                break
        
        if not candidate:
            self.view.show_error("ข้อผิดพลาด", f"ไม่พบผู้สมัครรหัส: {candidate_id}")
            return
        
        # สร้างหน้าต่างรายละเอียด
        detail_window = tk.Toplevel(self.view.root)
        detail_window.title(f"รายละเอียดผู้สมัคร - {candidate['first_name']} {candidate['last_name']}")
        detail_window.geometry("900x650")
        detail_window.grab_set()
        detail_window.resizable(True, True)
        
        # Header frame
        header_frame = tk.Frame(detail_window, bg='#2196F3', height=60)
        header_frame.pack(fill='x')
        header_frame.pack_propagate(False)
        
        tk.Label(header_frame, text=f"ข้อมูลผู้สมัคร", 
                font=('Arial', 16, 'bold'), fg='white', bg='#2196F3').pack(expand=True)
        
        # Main content frame
        content_frame = tk.Frame(detail_window)
        content_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Info frame
        info_frame = tk.LabelFrame(content_frame, text="ข้อมูลส่วนตัว", font=('Arial', 12, 'bold'))
        info_frame.pack(fill='x', pady=(0, 10))
        
        info_content = tk.Frame(info_frame)
        info_content.pack(fill='x', padx=10, pady=10)
        
        # แสดงข้อมูลผู้สมัคร
        info_data = [
            ("รหัสผู้สมัคร:", candidate['candidate_id']),
            ("ชื่อ-นามสกุล:", f"{candidate['first_name']} {candidate['last_name']}"),
            ("อีเมล:", candidate['email']),
            ("บทบาท:", "ผู้สมัคร" if candidate['role'] == 'candidate' else 'แอดมิน')
        ]
        
        for i, (label, value) in enumerate(info_data):
            row_frame = tk.Frame(info_content)
            row_frame.pack(fill='x', pady=2)
            
            tk.Label(row_frame, text=label, font=('Arial', 11, 'bold'), width=15, anchor='w').pack(side='left')
            tk.Label(row_frame, text=value, font=('Arial', 11), anchor='w').pack(side='left', fill='x')
        
        # Tree สำหรับแสดงใบสมัคร
        columns = ('job_id', 'title', 'company', 'date', 'deadline', 'status')
        apps_tree = ttk.Treeview(tree_container, columns=columns, show='headings', height=12)
        
        # กำหนด headings
        apps_tree.heading('job_id', text='รหัสงาน')
        apps_tree.heading('title', text='ตำแหน่ง')
        apps_tree.heading('company', text='บริษัท')
        apps_tree.heading('date', text='วันที่สมัคร')
        apps_tree.heading('deadline', text='วันสุดท้าย')
        apps_tree.heading('status', text='สถานะ')
        
        # กำหนดความกว้างคอลัมน์
        apps_tree.column('job_id', width=80, anchor='center')
        apps_tree.column('title', width=180, anchor='w')
        apps_tree.column('company', width=120, anchor='w')
        apps_tree.column('date', width=100, anchor='center')
        apps_tree.column('deadline', width=100, anchor='center')
        apps_tree.column('status', width=80, anchor='center')
        
        # เพิ่ม scrollbars
        v_scrollbar = ttk.Scrollbar(tree_container, orient='vertical', command=apps_tree.yview)
        h_scrollbar = ttk.Scrollbar(tree_container, orient='horizontal', command=apps_tree.xview)
        apps_tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Pack treeview และ scrollbars
        apps_tree.grid(row=0, column=0, sticky='nsew')
        v_scrollbar.grid(row=0, column=1, sticky='ns')
        h_scrollbar.grid(row=1, column=0, sticky='ew')
        
        # Configure grid weights
        tree_container.grid_rowconfigure(0, weight=1)
        tree_container.grid_columnconfigure(0, weight=1)
        
        # ดึงข้อมูลใบสมัคร
        print(f"🔍 กำลังค้นหาใบสมัครของผู้สมัครรหัส: {candidate_id}")
        applications = self.model.get_candidate_applications(candidate_id)
        print(f"📋 พบใบสมัคร {len(applications)} รายการ")
        
        if applications:
            # เรียงตามวันที่สมัครล่าสุด
            applications.sort(key=lambda x: x['application_date'], reverse=True)
            
            for app in applications:
                status_text = "🟢 เปิด" if app['status'] == 'open' else "🔴 ปิด"
                
                # เพิ่มข้อมูลใน tree
                item_id = apps_tree.insert('', 'end', values=(
                    app['job_id'],
                    app['job_title'][:30] + ('...' if len(app['job_title']) > 30 else ''),
                    app['company_name'][:20] + ('...' if len(app['company_name']) > 20 else ''),
                    app['application_date'],
                    app['deadline'],
                    status_text
                ))
                
                # เปลี่ยนสีตามสถานะ
                if app['status'] == 'closed':
                    apps_tree.set(item_id, 'status', '🔴 ปิด')
        else:
            # ถ้าไม่มีใบสมัคร
            apps_tree.insert('', 'end', values=('', 'ยังไม่มีการสมัครงาน', '', '', '', ''))
        
        # Summary frame
        summary_frame = tk.Frame(content_frame)
        summary_frame.pack(fill='x', pady=(10, 0))
        
        total_apps = len(applications)
        open_apps = len([a for a in applications if a['status'] == 'open'])
        closed_apps = total_apps - open_apps
        
        summary_text = f"📊 สรุป: สมัครทั้งหมด {total_apps} ตำแหน่ง | เปิดรับสมัคร {open_apps} ตำแหน่ง | ปิดแล้ว {closed_apps} ตำแหน่ง"
        
        summary_label = tk.Label(summary_frame, text=summary_text, 
                               font=('Arial', 11, 'bold'), fg='#1976D2')
        summary_label.pack()
        
        # ปุ่มปิดหน้าต่าง
        button_frame = tk.Frame(content_frame)
        button_frame.pack(fill='x', pady=(10, 0))
        
        close_btn = tk.Button(button_frame, text="ปิด", command=detail_window.destroy,
                            bg='#757575', fg='white', font=('Arial', 10), width=15)
        close_btn.pack()
        
        # เพิ่ม double-click เพื่อดูรายละเอียดงาน
        def on_double_click(event):
            selection = apps_tree.selection()
            if selection and total_apps > 0:
                item = apps_tree.item(selection[0])
                job_id = item['values'][0]
                if job_id:  # ถ้ามี job_id
                    self.show_job_detail_for_admin(job_id)
        
        apps_tree.bind('<Double-1>', on_double_click)
        
        self.view.set_status(f"แสดงรายละเอียดผู้สมัคร: {candidate['first_name']} {candidate['last_name']}")

    def show_job_detail_for_admin(self, job_id):
        """แสดงรายละเอียดงานสำหรับแอดมิน"""
        jobs = self.model.get_jobs()
        job = next((j for j in jobs if j['job_id'] == str(job_id)), None)
        
        if not job:
            self.view.show_error("ข้อผิดพลาด", "ไม่พบข้อมูลตำแหน่งงาน")
            return
        
        companies = self.model.get_companies()
        company = next((c for c in companies if c['company_id'] == job['company_id']), None)
        
        detail_window = tk.Toplevel(self.view.root)
        detail_window.title(f"รายละเอียดงาน - {job['job_title']}")
        detail_window.geometry("600x500")
        detail_window.grab_set()
        
        # Header
        header_frame = tk.Frame(detail_window, bg='#4CAF50')
        header_frame.pack(fill='x')
        
        tk.Label(header_frame, text=job['job_title'], 
                font=('Arial', 16, 'bold'), fg='white', bg='#4CAF50').pack(pady=10)
        
        # Content
        content_frame = tk.Frame(detail_window)
        content_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        info_text = f"""บริษัท: {company['company_name'] if company else 'Unknown'}
ที่อยู่: {company['location'] if company else 'ไม่ระบุ'}
อีเมล: {company['email'] if company else 'ไม่ระบุ'}

รหัสตำแหน่ง: {job['job_id']}
วันสุดท้าย: {job['deadline']}
สถานะ: {'🟢 เปิดรับสมัคร' if job['status'] == 'open' else '🔴 ปิดรับสมัคร'}
ผู้สมัครทั้งหมด: {self.model.get_job_application_count(job['job_id'])} คน

รายละเอียดงาน:
{job['description']}"""
        
        text_widget = tk.Text(content_frame, font=('Arial', 11), wrap='word', height=15)
        text_widget.pack(fill='both', expand=True)
        text_widget.insert('1.0', info_text)
        text_widget.config(state='disabled')  # Read-only
        
        tk.Button(content_frame, text="ปิด", command=detail_window.destroy,
                 bg='#757575', fg='white', font=('Arial', 10), width=15).pack(pady=10)

    def show_job_applicants(self):
        """แสดงรายชื่อผู้สมัครในตำแหน่งงาน"""
        if not hasattr(self.view, 'jobs_tree'):
            return

        selection = self.view.jobs_tree.selection()
        if not selection:
            self.view.show_error("ข้อผิดพลาด", "กรุณาเลือกตำแหน่งงาน")
            return

        item = self.view.jobs_tree.item(selection[0])
        job_id = item['values'][0]
        job_title = item['values'][1]
        
        # สร้างหน้าต่างแสดงผู้สมัคร
        applicants_window = tk.Toplevel(self.view.root)
        applicants_window.title(f"ผู้สมัคร - {job_title}")
        applicants_window.geometry("700x500")
        applicants_window.grab_set()
        
        # Header
        header_frame = tk.Frame(applicants_window, bg='#4CAF50')
        header_frame.pack(fill='x')
        
        tk.Label(header_frame, text=f"ผู้สมัครตำแหน่ง: {job_title}", 
                font=('Arial', 14, 'bold'), fg='white', bg='#4CAF50').pack(pady=10)
        
        # Applicants tree
        tree_frame = tk.Frame(applicants_window)
        tree_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        applicants_tree = ttk.Treeview(tree_frame, 
                                     columns=('id', 'name', 'email', 'date'), 
                                     show='headings', height=15)
        applicants_tree.heading('id', text='รหัสผู้สมัคร')
        applicants_tree.heading('name', text='ชื่อ-นามสกุล')
        applicants_tree.heading('email', text='อีเมล')
        applicants_tree.heading('date', text='วันที่สมัคร')
        
        applicants_tree.column('id', width=100)
        applicants_tree.column('name', width=180)
        applicants_tree.column('email', width=200)
        applicants_tree.column('date', width=120)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=applicants_tree.yview)
        applicants_tree.configure(yscrollcommand=scrollbar.set)
        
        applicants_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # ดึงข้อมูลผู้สมัคร
        applicants = self.model.get_job_applicants(str(job_id))
        
        for applicant in applicants:
            applicants_tree.insert('', 'end', values=(
                applicant['candidate_id'], applicant['name'], 
                applicant['email'], applicant['application_date']
            ))
        
        # Summary
        summary_frame = tk.Frame(applicants_window)
        summary_frame.pack(fill='x', padx=20, pady=10)
        
        tk.Label(summary_frame, text=f"จำนวนผู้สมัครทั้งหมด: {len(applicants)} คน",
                font=('Arial', 12, 'bold')).pack()

    def show_job_detail(self):
        """แสดงรายละเอียดตำแหน่งงาน (สำหรับ candidate)"""
        if not hasattr(self.view, 'jobs_tree'):
            return

        selection = self.view.jobs_tree.selection()
        if not selection:
            self.view.show_error("ข้อผิดพลาด", "กรุณาเลือกตำแหน่งงาน")
            return

        item = self.view.jobs_tree.item(selection[0])
        job_id = item['values'][0]
        
        # หาข้อมูลงาน
        jobs = self.model.get_jobs()
        job = next((j for j in jobs if j['job_id'] == str(job_id)), None)
        
        if not job:
            self.view.show_error("ข้อผิดพลาด", "ไม่พบข้อมูลตำแหน่งงาน")
            return
        
        # หาข้อมูลบริษัท
        companies = self.model.get_companies()
        company = next((c for c in companies if c['company_id'] == job['company_id']), None)
        
        # สร้างหน้าต่างรายละเอียด
        detail_window = tk.Toplevel(self.view.root)
        detail_window.title(f"รายละเอียด - {job['job_title']}")
        detail_window.geometry("600x500")
        detail_window.grab_set()
        
        # Header
        header_frame = tk.Frame(detail_window, bg='#FF9800')
        header_frame.pack(fill='x')
        
        tk.Label(header_frame, text=job['job_title'], 
                font=('Arial', 16, 'bold'), fg='white', bg='#FF9800').pack(pady=10)
        
        # Content frame
        content_frame = tk.Frame(detail_window)
        content_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Job info
        info_text = f"""บริษัท: {company['company_name'] if company else 'Unknown'}
ที่อยู่บริษัท: {company['location'] if company else 'ไม่ระบุ'}
อีเมลบริษัท: {company['email'] if company else 'ไม่ระบุ'}

รหัสตำแหน่ง: {job['job_id']}
วันสุดท้ายในการสมัคร: {job['deadline']}
สถานะ: {'เปิดรับสมัคร' if job['status'] == 'open' else 'ปิดรับสมัคร'}

รายละเอียดงาน:
{job['description']}
"""
        
        info_label = tk.Label(content_frame, text=info_text, 
                            font=('Arial', 11), justify='left', wraplength=550)
        info_label.pack(anchor='w')
        
        # Check if already applied
        applications = self.model.get_candidate_applications(self.current_user['candidate_id'])
        already_applied = any(app['job_id'] == job['job_id'] for app in applications)
        
        if already_applied:
            tk.Label(content_frame, text="✅ คุณได้สมัครตำแหน่งนี้แล้ว", 
                    font=('Arial', 12, 'bold'), fg='green').pack(pady=10)
        else:
            apply_btn = tk.Button(content_frame, text="สมัครงาน", 
                                command=lambda: self.apply_specific_job(job_id, detail_window),
                                bg='#4CAF50', fg='white', font=('Arial', 12), width=20)
            apply_btn.pack(pady=20)

    def apply_specific_job(self, job_id, parent_window):
        """สมัครงานจากหน้ารายละเอียด"""
        success, message = self.model.add_application(str(job_id), self.current_user['candidate_id'])
        
        if success:
            self.view.show_message("สำเร็จ", message)
            parent_window.destroy()
            self.refresh_my_applications()
            # กลับไปที่แท็บตำแหน่งงาน
            self.view.notebook.select(0)
        else:
            self.view.show_error("ข้อผิดพลาด", message)

    def apply_job(self):
        """สมัครงาน"""
        if not hasattr(self.view, 'jobs_tree'):
            return

        selection = self.view.jobs_tree.selection()
        if not selection:
            self.view.show_error("ข้อผิดพลาด", "กรุณาเลือกตำแหน่งงาน")
            return

        item = self.view.jobs_tree.item(selection[0])
        job_id = item['values'][0]
        
        # ยืนยันการสมัคร
        job_title = item['values'][1]
        if not self.view.show_confirmation("ยืนยันการสมัคร", 
                                         f"คุณต้องการสมัครตำแหน่ง '{job_title}' หรือไม่?"):
            return
        
        # สมัครงาน
        success, message = self.model.add_application(str(job_id), self.current_user['candidate_id'])
        
        if success:
            self.view.show_message("สำเร็จ", message)
            self.refresh_my_applications()
            # กลับไปที่แท็บตำแหน่งงาน
            self.view.notebook.select(0)
        else:
            self.view.show_error("ข้อผิดพลาด", message)

    def toggle_job_status(self):
        """เปิด/ปิดสถานะตำแหน่งงาน"""
        if not hasattr(self.view, 'jobs_tree'):
            return

        selection = self.view.jobs_tree.selection()
        if not selection:
            self.view.show_error("ข้อผิดพลาด", "กรุณาเลือกตำแหน่งงาน")
            return

        item = self.view.jobs_tree.item(selection[0])
        job_id = str(item['values'][0])
        current_status = item['values'][4]
        job_title = item['values'][1]
        
        new_status = 'closed' if current_status == 'open' else 'open'
        action = 'ปิด' if new_status == 'closed' else 'เปิด'
        
        if not self.view.show_confirmation("ยืนยันการเปลี่ยนสถานะ", 
                                         f"คุณต้องการ{action}รับสมัครตำแหน่ง '{job_title}' หรือไม่?"):
            return
        
        success, message = self.model.update_job_status(job_id, new_status)
        
        if success:
            self.view.show_message("สำเร็จ", message)
            self.refresh_jobs()
        else:
            self.view.show_error("ข้อผิดพลาด", message)

    def add_candidate(self, candidate_id, first_name, last_name, email):
        """เพิ่มผู้สมัครใหม่"""
        return self.model.add_candidate(candidate_id, first_name, last_name, email)

    def add_job(self, job_id, job_title, description, company_id, deadline):
        """เพิ่มตำแหน่งงานใหม่"""
        return self.model.add_job(job_id, job_title, description, company_id, deadline)

    def backup_data(self):
        """สำรองข้อมูล"""
        try:
            backup_dir = self.model.backup_data()
            self.view.show_message("สำเร็จ", f"สำรองข้อมูลเสร็จสิ้น\nบันทึกใน: {backup_dir}")
        except Exception as e:
            self.view.show_error("ข้อผิดพลาด", f"ไม่สามารถสำรองข้อมูลได้: {str(e)}")

    def export_data(self):
        """ส่งออกข้อมูล"""
        # สร้างตัวเลือก
        export_window = tk.Toplevel(self.view.root)
        export_window.title("ส่งออกข้อมูล")
        export_window.geometry("300x200")
        export_window.grab_set()
        
        tk.Label(export_window, text="เลือกข้อมูลที่ต้องการส่งออก:", 
                font=('Arial', 12, 'bold')).pack(pady=10)
        
        export_var = tk.StringVar(value="all")
        
        options = [
            ("ข้อมูลทั้งหมด", "all"),
            ("บริษัท", "companies"),
            ("ตำแหน่งงาน", "jobs"),
            ("ผู้สมัคร", "candidates"),
            ("ใบสมัครงาน", "applications")
        ]
        
        for text, value in options:
            tk.Radiobutton(export_window, text=text, variable=export_var, 
                          value=value, font=('Arial', 10)).pack(anchor='w', padx=20)
        
        def do_export():
            try:
                export_type = export_var.get()
                export_dir, files = self.model.export_data(export_type)
                export_window.destroy()
                self.view.show_message("สำเร็จ", 
                                     f"ส่งออกข้อมูลเสร็จสิ้น\nบันทึกใน: {export_dir}\nไฟล์: {len(files)} ไฟล์")
            except Exception as e:
                self.view.show_error("ข้อผิดพลาด", f"ไม่สามารถส่งออกข้อมูลได้: {str(e)}")
        
        btn_frame = tk.Frame(export_window)
        btn_frame.pack(pady=20)
        
        tk.Button(btn_frame, text="ส่งออก", command=do_export, 
                 bg='#4CAF50', fg='white', width=10).pack(side='left', padx=5)
        tk.Button(btn_frame, text="ยกเลิก", command=export_window.destroy, 
                 width=10).pack(side='left', padx=5)

    def run(self):
        """เรียกใช้แอปพลิเคชัน"""
        self.root.mainloop()