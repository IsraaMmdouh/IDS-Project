# 📘 دليل أوامر مشروع Employee Attrition HR Assistant

مرجع شامل لكل الأوامر اللي هتحتاجها أثناء تطوير وتشغيل المشروع.

---

## 📑 المحتويات

1. تشغيل المشروع (أساسي)
2. ML Tool
3. ChromaDB
4. Neo4j
5. LangGraph Agent
6. أوامر تشخيصية
7. حل المشاكل الشائعة
8. أوامر التنقل
9. أوامر الاختبار السريع
10. Git

---

## 1. تشغيل المشروع (أساسي)

### الذهاب لمجلد المشروع
cd C:\Users\Lenovo\Desktop\IDS\Project

### تفعيل الـ venv في PowerShell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1

### تفعيل الـ venv في CMD
venv\Scripts\activate.bat

### التأكد إنك على Python 3.11
python --version
where python

### الخروج من الـ venv
deactivate

---

## 2. ML Tool (الأداة الأولى)

### تدريب الموديل
python ml_tool\train_model.py

### اختبار دالة التوقع
python ml_tool\predict.py

### اختبار سريع (سطر واحد)
python -c "from ml_tool.predict import predict_attrition; import json; print(json.dumps(predict_attrition({'Age': 30, 'MonthlyIncome': 3000, 'OverTime': 'Yes'}), indent=2))"

---

## 3. ChromaDB (الأداة الثانية)

### بناء قاعدة البيانات
python vector_tool\build_db.py

### اختبار البحث (3 استعلامات)
python vector_tool\retrieve.py

### اختبار استعلام واحد
python -c "from vector_tool.retrieve import retrieve_hr_docs; import json; print(json.dumps(retrieve_hr_docs('overtime policy', k=2), indent=2, ensure_ascii=False))"

### اختبار سؤال مش موجود (لإثبات الحدود)
python -c "from vector_tool.retrieve import retrieve_hr_docs; import json; print(json.dumps(retrieve_hr_docs('weather today', k=2), indent=2, ensure_ascii=False))"

---

## 4. Neo4j (الأداة الثالثة)

### تشغيل Neo4j في Docker
docker run -d --name neo4j-hr -p 7474:7474 -p 7687:7687 -e NEO4J_AUTH=neo4j/password123 neo4j:latest

### التأكد إن Neo4j شغال
docker ps

### إيقاف Neo4j
docker stop neo4j-hr

### تشغيل Neo4j تاني
docker start neo4j-hr

### حذف الـ container
docker rm -f neo4j-hr

### بناء الـ Graph
python graph_tool\setup_neo4j.py

### اختبار الاستعلامات
python graph_tool\query_graph.py

---

## 5. LangGraph Agent

### تشغيل الـ Agent (CLI)
python agent\main.py

---

## 6. أوامر تشخيصية

### التأكد من الحزم المثبتة
pip list | findstr /I "chromadb sentence-transformers neo4j langgraph langchain scikit-learn pandas"

### التأكد من الـ Python interpreter
where python

### التأكد من الـ artifacts
dir ml_tool\artifacts

### التأكد من ChromaDB
dir vector_tool\chroma_db

### التأكد من المستندات
dir vector_tool\docs

---

## 7. حل المشاكل الشائعة

### لو الـ venv مش بيفعّل في PowerShell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass

### لو pip.exe blocked by Device Guard
python -m pip install <package>

### لو python.exe blocked by Application Control
- شغّل من CMD بدل PowerShell
- أو استخدم py -3.11

### لو ModuleNotFoundError
where python

### لو ChromaDB مش لاقي الـ collection
python vector_tool\build_db.py

### لو ملف الـ CSV مش موجود
dir data

---

## 8. أوامر التنقل

cd C:\Users\Lenovo\Desktop\IDS\Project
cd ml_tool
cd vector_tool
cd graph_tool
cd agent
dir
dir ml_tool
dir vector_tool\docs

---

## 9. أوامر الاختبار السريع (للميتينج)

### اختبار ML
python -c "from ml_tool.predict import predict_attrition; import json; print(json.dumps(predict_attrition({'Age': 29, 'MonthlyIncome': 3000, 'OverTime': 'Yes', 'JobSatisfaction': 1, 'YearsAtCompany': 1, 'MaritalStatus': 'Single', 'Department': 'Sales', 'JobRole': 'Sales Representative'}), indent=2))"

### اختبار ChromaDB
python -c "from vector_tool.retrieve import retrieve_hr_docs; import json; print(json.dumps(retrieve_hr_docs('overtime policy', k=2), indent=2, ensure_ascii=False))"

### اختبار ChromaDB بسؤال تاني
python -c "from vector_tool.retrieve import retrieve_hr_docs; import json; print(json.dumps(retrieve_hr_docs('career development', k=2), indent=2, ensure_ascii=False))"

### اختبار ChromaDB بسؤال مش موجود
python -c "from vector_tool.retrieve import retrieve_hr_docs; import json; print(json.dumps(retrieve_hr_docs('weather today', k=2), indent=2, ensure_ascii=False))"

---

## 10. Git

### تهيئة Git
git init
git add .
git commit -m "Initial project setup"

### إضافة remote
git remote add origin https://github.com/USERNAME/REPO.git
git branch -M main
git push -u origin main

### تحديث الكود
git add .
git commit -m "Update message"
git push

---

## 📊 ملخص سريع — أهم 5 أوامر

1. Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
2. .\venv\Scripts\Activate.ps1
3. python ml_tool\train_model.py
4. python vector_tool\build_db.py
5. python vector_tool\retrieve.py

---

## 🎯 ترتيب التشغيل من الصفر

cd C:\Users\Lenovo\Desktop\IDS\Project
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
python ml_tool\train_model.py
python vector_tool\build_db.py

---

## 💡 نصائح

- دايمًا فعّل الـ venv قبل أي أمر Python.
- دايمًا تأكد إنك في C:\Users\Lenovo\Desktop\IDS\Project قبل تشغيل الأوامر.
- لو ظهر خطأ، اقرأ آخر سطرين — غالبًا بيقولك السبب.
- احفظ الملف ده كمرجع سريع.
