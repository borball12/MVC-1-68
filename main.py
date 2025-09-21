#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Job Fair Management System
===========================

ระบบจัดการงาน Job Fair สำหรับภาควิชาวิทยาการคอมพิวเตอร์
ใช้แนวคิด MVC (Model-View-Controller) Design Pattern

Author: Job Fair System Development Team
Version: 1.0
Created: 2025
"""

import sys
import os
import tkinter as tk
from tkinter import messagebox

# เพิ่ม path สำหรับ import modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from controller import Controller
except ImportError as e:
    print(f"ข้อผิดพลาด: ไม่สามารถ import Controller ได้ - {e}")
    sys.exit(1)

def main():
    """ฟังก์ชันหลักของโปรแกรม"""
    try:
        # สร้าง Controller และเริ่มต้นระบบ
        print("🚀 กำลังเริ่มต้นระบบ Job Fair Management System...")
        print("📁 กำลังตรวจสอบและสร้างไฟล์ข้อมูล...")
        
        app = Controller()
        
        print("✅ ระบบพร้อมใช้งาน!")
        print("📋 ข้อมูลตัวอย่างที่สามารถใช้ล็อกอิน:")
        print("   👤 Admin: admin@jobfair.com")
        print("   👤 Candidate: somchai@email.com, somying@email.com")
        print("=" * 50)
        
        # เริ่มต้นแอปพลิเคชัน
        app.run()
        
    except Exception as e:
        error_msg = f"เกิดข้อผิดพลาดในการเริ่มต้นระบบ:\n{str(e)}"
        print(f"❌ {error_msg}")
        
        # แสดง error dialog หากมี tkinter
        try:
            root = tk.Tk()
            root.withdraw()  # ซ่อน root window
            messagebox.showerror("ข้อผิดพลาด", error_msg)
            root.destroy()
        except:
            pass
            
        sys.exit(1)

def check_dependencies():
    """ตรวจสอบ dependencies ที่จำเป็น"""
    required_modules = ['tkinter', 'csv', 'datetime', 're', 'os']
    missing_modules = []
    
    for module in required_modules:
        try:
            __import__(module)
        except ImportError:
            missing_modules.append(module)
    
    if missing_modules:
        print("❌ ขาด modules ที่จำเป็น:")
        for module in missing_modules:
            print(f"   - {module}")
        sys.exit(1)
    
    print("✅ ตรวจสอบ dependencies เรียบร้อย")

def show_system_info():
    """แสดงข้อมูลระบบ"""
    print("=" * 50)
    print("🎓 Job Fair Management System")
    print("   ระบบจัดการงาน Job Fair")
    print("   ภาควิชาวิทยาการคอมพิวเตอร์")
    print("=" * 50)
    print(f"📍 Python Version: {sys.version}")
    print(f"📍 Platform: {sys.platform}")
    print(f"📍 Working Directory: {os.getcwd()}")
    print("=" * 50)

def setup_environment():
    """ตั้งค่าสภาพแวดล้อม"""
    # ตั้งค่า encoding สำหรับ Windows
    if sys.platform.startswith('win'):
        os.environ['PYTHONIOENCODING'] = 'utf-8'
    
    # ตรวจสอบและสร้างโฟลเดอร์ที่จำเป็น
    required_dirs = ['data', 'backup', 'export']
    for directory in required_dirs:
        if not os.path.exists(directory):
            try:
                os.makedirs(directory)
                print(f"✅ สร้างโฟลเดอร์: {directory}")
            except OSError as e:
                print(f"⚠️ ไม่สามารถสร้างโฟลเดอร์ {directory}: {e}")

if __name__ == "__main__":
    # แสดงข้อมูลระบบ
    show_system_info()
    
    # ตรวจสอบ dependencies
    check_dependencies()
    
    # ตั้งค่าสภาพแวดล้อม
    setup_environment()
    
    # เริ่มต้นโปรแกรม
    main()