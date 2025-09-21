import csv
import os
from datetime import datetime
import re
from typing import List, Dict, Optional

class Model:
    def __init__(self):
        self.companies_file = 'data/companies.csv'
        self.jobs_file = 'data/jobs.csv' 
        self.candidates_file = 'data/candidates.csv'
        self.applications_file = 'data/applications.csv'
        self.ensure_data_directory()
        self.init_csv_files()
        self.create_sample_data()

    def ensure_data_directory(self):
        """สร้างโฟลเดอร์ data หากยังไม่มี"""
        if not os.path.exists('data'):
            os.makedirs('data')

    def init_csv_files(self):
        """สร้างไฟล์ CSV หากยังไม่มี"""
        files_headers = {
            self.companies_file: ['company_id', 'company_name', 'email', 'location'],
            self.jobs_file: ['job_id', 'job_title', 'description', 'company_id', 'deadline', 'status'],
            self.candidates_file: ['candidate_id', 'first_name', 'last_name', 'email', 'role'],
            self.applications_file: ['job_id', 'candidate_id', 'application_date']
        }
        
        for file, headers in files_headers.items():
            if not os.path.exists(file):
                with open(file, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    writer.writerow(headers)

    def create_sample_data(self):
        """สร้างข้อมูลตัวอย่าง"""
        # ตรวจสอบว่ามีข้อมูลอยู่แล้วหรือไม่
        if self.get_companies():
            return

        # บริษัทตัวอย่าง
        companies = [
            ['10000001', 'TechCorp Ltd.', 'hr@techcorp.com', 'Bangkok'],
            ['20000002', 'DataSoft Inc.', 'jobs@datasoft.com', 'Chiang Mai'],
            ['30000003', 'CloudTech Solutions', 'careers@cloudtech.com', 'Phuket']
        ]

        # ตำแหน่งงานตัวอย่าง
        jobs = [
            ['10000001', 'Software Developer', 'Develop web applications using Python/Django', '10000001', '2025-12-31', 'open'],
            ['10000002', 'Frontend Developer', 'Create responsive web interfaces', '10000001', '2025-12-25', 'open'],
            ['10000003', 'Backend Developer', 'Build server-side applications', '10000001', '2025-11-30', 'open'],
            ['20000001', 'Data Scientist', 'Analyze data and build ML models', '20000002', '2025-12-15', 'open'],
            ['20000002', 'Data Analyst', 'Create reports and dashboards', '20000002', '2025-12-20', 'open'],
            ['20000003', 'ML Engineer', 'Deploy machine learning models', '20000002', '2025-11-25', 'open'],
            ['30000001', 'Cloud Architect', 'Design cloud infrastructure', '30000003', '2025-12-10', 'open'],
            ['30000002', 'DevOps Engineer', 'Manage CI/CD pipelines', '30000003', '2025-12-05', 'open'],
            ['30000003', 'System Administrator', 'Maintain server systems', '30000003', '2025-11-28', 'open'],
            ['30000004', 'Network Engineer', 'Configure network infrastructure', '30000003', '2025-12-01', 'open'],
            ['40000001', 'Project Manager', 'Lead software development projects', '10000001', '2025-12-31', 'open']
        ]

        # ผู้สมัครตัวอย่าง (รวมแอดมิน)
        candidates = [
            ['90000001', 'Admin', 'System', 'admin@jobfair.com', 'admin'],
            ['10000001', 'สมชาย', 'ใจดี', 'somchai@email.com', 'candidate'],
            ['10000002', 'สมหญิง', 'ใจงาม', 'somying@email.com', 'candidate'],
            ['10000003', 'กิตติ', 'เรืองโรจน์', 'kitti@email.com', 'candidate'],
            ['10000004', 'อนันต์', 'สุขใส', 'anan@email.com', 'candidate'],
            ['10000005', 'พิมพ์', 'งามสง่า', 'pim@email.com', 'candidate'],
            ['10000006', 'วิทย์', 'ปัญญาดี', 'wit@email.com', 'candidate'],
            ['10000007', 'นิดา', 'เฉลียวฉลาด', 'nida@email.com', 'candidate'],
            ['10000008', 'ธนา', 'มั่งมี', 'thana@email.com', 'candidate'],
            ['10000009', 'ศิริ', 'โชคดี', 'siri@email.com', 'candidate'],
            ['10000010', 'ประสิทธิ์', 'เก่งกาจ', 'prasit@email.com', 'candidate'],
            ['10000011', 'มาลี', 'สวยงาม', 'malee@email.com', 'candidate']
        ]

        # เขียนข้อมูลลงไฟล์
        self.write_csv(self.companies_file, companies)
        self.write_csv(self.jobs_file, jobs)
        self.write_csv(self.candidates_file, candidates)

        # ใบสมัครงานตัวอย่าง
        applications = [
            ['10000001', '10000001', '2025-09-15'],
            ['10000002', '10000001', '2025-09-16'],
            ['20000001', '10000002', '2025-09-17'],
            ['30000001', '10000003', '2025-09-18']
        ]
        self.write_csv(self.applications_file, applications)

    def write_csv(self, filename, data):
        """เขียนข้อมูลลงไฟล์ CSV (append)"""
        with open(filename, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerows(data)

    def save_csv(self, filename, data, headers):
        """บันทึกข้อมูลทั้งหมดลงไฟล์ CSV (overwrite)"""
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(headers)
            writer.writerows(data)

    def read_csv(self, filename):
        """อ่านข้อมูลจากไฟล์ CSV"""
        data = []
        if os.path.exists(filename):
            with open(filename, 'r', newline='', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                data = list(reader)
        return data

    def backup_data(self):
        """สำรองข้อมูล"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_dir = f'backup_{timestamp}'
        
        if not os.path.exists(backup_dir):
            os.makedirs(backup_dir)
        
        import shutil
        files = [self.companies_file, self.jobs_file, self.candidates_file, self.applications_file]
        
        for file in files:
            if os.path.exists(file):
                filename = os.path.basename(file)
                shutil.copy2(file, os.path.join(backup_dir, filename))
        
        return backup_dir

    # === CRUD Operations ===

    def get_companies(self):
        return self.read_csv(self.companies_file)

    def get_jobs(self):
        return self.read_csv(self.jobs_file)

    def get_open_jobs(self):
        """ดึงตำแหน่งงานที่เปิดรับสมัคร"""
        jobs = self.get_jobs()
        return [job for job in jobs if job['status'] == 'open']

    def get_candidates(self):
        return self.read_csv(self.candidates_file)

    def get_candidate_users(self):
        """ดึงเฉพาะผู้สมัคร (ไม่รวมแอดมิน)"""
        candidates = self.get_candidates()
        return [c for c in candidates if c['role'] == 'candidate']

    def get_applications(self):
        return self.read_csv(self.applications_file)

    def add_company(self, company_id, company_name, email, location):
        """เพิ่มบริษัทใหม่"""
        if not self.validate_id(company_id):
            return False, "รหัสบริษัทต้องเป็นเลข 8 หลัก และหลักแรกไม่เป็น 0"
        
        if not self.validate_email(email):
            return False, "รูปแบบอีเมลไม่ถูกต้อง"
        
        # ตรวจสอบรหัสซ้ำ
        companies = self.get_companies()
        if any(c['company_id'] == company_id for c in companies):
            return False, "รหัสบริษัทซ้ำ"
        
        # เพิ่มบริษัทใหม่
        self.write_csv(self.companies_file, [[company_id, company_name, email, location]])
        return True, "เพิ่มบริษัทสำเร็จ"

    def add_job(self, job_id, job_title, description, company_id, deadline, status='open'):
        """เพิ่มตำแหน่งงานใหม่"""
        if not self.validate_id(job_id):
            return False, "รหัสตำแหน่งต้องเป็นเลข 8 หลัก และหลักแรกไม่เป็น 0"
        
        # ตรวจสอบรหัสซ้ำ
        jobs = self.get_jobs()
        if any(j['job_id'] == job_id for j in jobs):
            return False, "รหัสตำแหน่งซ้ำ"
        
        # ตรวจสอบว่ามีบริษัทนี้หรือไม่
        companies = self.get_companies()
        if not any(c['company_id'] == company_id for c in companies):
            return False, "ไม่พบบริษัทนี้"
        
        # ตรวจสอบวันที่
        try:
            deadline_date = datetime.strptime(deadline, '%Y-%m-%d')
            if deadline_date.date() <= datetime.now().date():
                return False, "วันปิดรับสมัครต้องเป็นอนาคต"
        except ValueError:
            return False, "รูปแบบวันที่ไม่ถูกต้อง (YYYY-MM-DD)"
        
        # เพิ่มตำแหน่งงานใหม่
        self.write_csv(self.jobs_file, [[job_id, job_title, description, company_id, deadline, status]])
        return True, "เพิ่มตำแหน่งงานสำเร็จ"

    def add_candidate(self, candidate_id, first_name, last_name, email, role='candidate'):
        """เพิ่มผู้สมัครใหม่"""
        if not self.validate_id(candidate_id):
            return False, "รหัสผู้สมัครต้องเป็นเลข 8 หลัก และหลักแรกไม่เป็น 0"
        
        if not self.validate_email(email):
            return False, "รูปแบบอีเมลไม่ถูกต้อง"
        
        # ตรวจสอบรหัสซ้ำ
        candidates = self.get_candidates()
        if any(c['candidate_id'] == candidate_id for c in candidates):
            return False, "รหัสผู้สมัครซ้ำ"
        
        # ตรวจสอบอีเมลซ้ำ
        if any(c['email'] == email for c in candidates):
            return False, "อีเมลซ้ำ"
        
        # เพิ่มผู้สมัครใหม่
        self.write_csv(self.candidates_file, [[candidate_id, first_name, last_name, email, role]])
        return True, "เพิ่มผู้สมัครสำเร็จ"

    def update_job_status(self, job_id, new_status):
        """อัพเดทสถานะตำแหน่งงาน"""
        jobs = self.get_jobs()
        job_found = False
        
        for job in jobs:
            if job['job_id'] == job_id:
                job['status'] = new_status
                job_found = True
                break
        
        if not job_found:
            return False, "ไม่พบตำแหน่งงาน"
        
        # บันทึกข้อมูลใหม่
        headers = ['job_id', 'job_title', 'description', 'company_id', 'deadline', 'status']
        job_data = [[j['job_id'], j['job_title'], j['description'], 
                     j['company_id'], j['deadline'], j['status']] for j in jobs]
        self.save_csv(self.jobs_file, job_data, headers)
        return True, "อัพเดทสถานะสำเร็จ"

    # === Validation Methods ===

    def validate_id(self, id_str):
        """ตรวจสอบรหัส 8 หลัก ไม่ขึ้นต้นด้วย 0"""
        if not id_str or len(id_str) != 8:
            return False
        if not id_str.isdigit():
            return False
        if id_str[0] == '0':
            return False
        return True

    def authenticate(self, email, role=None):
        """ยืนยันตัวตน"""
        candidates = self.get_candidates()
        for candidate in candidates:
            if candidate['email'] == email:
                if role is None or candidate['role'] == role:
                    return candidate
        return None

    def validate_email(self, email):
        """ตรวจสอบรูปแบบอีเมล"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None

    def add_application(self, job_id, candidate_id):
        """เพิ่มใบสมัครงาน"""
        # ตรวจสอบว่าสมัครแล้วหรือยัง
        applications = self.get_applications()
        for app in applications:
            if app['job_id'] == job_id and app['candidate_id'] == candidate_id:
                return False, "คุณได้สมัครตำแหน่งนี้แล้ว"

        # ตรวจสอบวันที่
        jobs = self.get_jobs()
        job = next((j for j in jobs if j['job_id'] == job_id), None)
        if not job:
            return False, "ไม่พบตำแหน่งงาน"

        if job['status'] != 'open':
            return False, "ตำแหน่งนี้ปิดรับสมัครแล้ว"

        deadline = datetime.strptime(job['deadline'], '%Y-%m-%d')
        today = datetime.now()
        if today.date() > deadline.date():
            return False, "หมดเวลาสมัครแล้ว"

        # เพิ่มใบสมัคร
        application_date = today.strftime('%Y-%m-%d')
        self.write_csv(self.applications_file, [[job_id, candidate_id, application_date]])

        return True, "สมัครงานสำเร็จ"

    def get_candidate_applications(self, candidate_id):
        """ดูใบสมัครของผู้สมัครคนหนึ่ง"""
        print(f"🔍 Model: กำลังค้นหาใบสมัครของผู้สมัครรหัส: {candidate_id}")
        
        applications = self.get_applications()
        jobs = self.get_jobs()
        companies = self.get_companies()
        
        print(f"📋 พบใบสมัครทั้งหมด: {len(applications)} รายการ")
        print(f"💼 พบงานทั้งหมด: {len(jobs)} ตำแหน่ง")
        print(f"🏢 พบบริษัททั้งหมด: {len(companies)} บริษัท")
        
        result = []
        candidate_apps = 0
        
        for app in applications:
            print(f"📄 ตรวจสอบใบสมัคร: job_id={app['job_id']}, candidate_id={app['candidate_id']}")
            
            if str(app['candidate_id']) == str(candidate_id):
                candidate_apps += 1
                print(f"✅ พบใบสมัครที่ตรง: {candidate_apps}")
                
                # หางาน
                job = None
                for j in jobs:
                    if j['job_id'] == app['job_id']:
                        job = j
                        break
                
                if job:
                    print(f"💼 พบงาน: {job['job_title']}")
                    
                    # หาบริษัท
                    company = None
                    for c in companies:
                        if c['company_id'] == job['company_id']:
                            company = c
                            break
                    
                    company_name = company['company_name'] if company else 'ไม่พบข้อมูลบริษัท'
                    
                    result.append({
                        'job_id': app['job_id'],
                        'job_title': job['job_title'],
                        'company_name': company_name,
                        'application_date': app['application_date'],
                        'deadline': job['deadline'],
                        'status': job['status']
                    })
                    print(f"✅ เพิ่มข้อมูลใบสมัคร: {job['job_title']} - {company_name}")
                else:
                    print(f"⚠️ ไม่พบงานรหัส: {app['job_id']}")
        
        print(f"📊 ผลลัพธ์สุดท้าย: พบใบสมัครของผู้สมัครนี้ {len(result)} รายการ")
        return result

    def get_job_application_count(self, job_id):
        """นับจำนวนผู้สมัครในตำแหน่งงาน"""
        applications = self.get_applications()
        count = sum(1 for app in applications if app['job_id'] == job_id)
        return count

    def get_job_applicants(self, job_id):
        """ดูรายชื่อผู้สมัครในตำแหน่งงาน"""
        applications = self.get_applications()
        candidates = self.get_candidates()
        
        result = []
        for app in applications:
            if app['job_id'] == job_id:
                candidate = next((c for c in candidates if c['candidate_id'] == app['candidate_id']), None)
                if candidate:
                    result.append({
                        'candidate_id': candidate['candidate_id'],
                        'name': f"{candidate['first_name']} {candidate['last_name']}",
                        'email': candidate['email'],
                        'application_date': app['application_date']
                    })
        
        return sorted(result, key=lambda x: x['application_date'], reverse=True)

    def export_data(self, export_type='all'):
        """ส่งออกข้อมูล"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        export_dir = f'export_{timestamp}'
        
        if not os.path.exists(export_dir):
            os.makedirs(export_dir)
        
        import shutil
        
        if export_type == 'all':
            files = [self.companies_file, self.jobs_file, self.candidates_file, self.applications_file]
        else:
            file_map = {
                'companies': [self.companies_file],
                'jobs': [self.jobs_file],
                'candidates': [self.candidates_file],
                'applications': [self.applications_file]
            }
            files = file_map.get(export_type, [])
        
        exported_files = []
        for file in files:
            if os.path.exists(file):
                filename = os.path.basename(file)
                export_path = os.path.join(export_dir, filename)
                shutil.copy2(file, export_path)
                exported_files.append(export_path)
        
        return export_dir, exported_files