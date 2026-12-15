import fitz, pathlib,re,pandas as pd
# Run from the project root, with the source PDFs in Data.
base=pathlib.Path('Data')
files={2006:'0607_final.pdf',2007:'FINAL_REPORT_07-08_2_.pdf',2008:'0809_Final_Reportb.pdf',2009:'09-10_FINAL_REPORT_BOOK.pdf',2010:'2010-11_Final_Report.pdf',2011:'11-12_Final_Reports.pdf',2012:'2012-2013FinalReports_1_.pdf',2013:'2013-14_Final_Report.pdf',2014:'2014-15_Memebership_Reports.pdf',2015:'15-16_Final_Reports.pdf',2016:'2016-17_Final_Report.pdf',2017:'2017-18_Final_Registration_Report.pdf',2018:'2018-19_Final_Registration_Report.pdf',2019:'2019-20_USAH_Registration_Report_Final_33_.pdf',2020:'2020-21_Season_USA_Hockey_Final_Registration_Report.pdf',2021:'Registration_Report_2021-22.pdf',2022:'22-23_Final_Registration_Report.pdf',2023:'2023-24_Final_Registration_Report.pdf',2024:'2024-25_Season_Final_Registration_Reports.pdf',2025:'2025-26_Season_Annual_Meeting_Registration_Report.pdf'}
def lines(p):
 w=sorted(p.get_text('words'),key=lambda w:((w[1]+w[3])/2,w[0])); groups=[]
 for a in w:
  y=(a[1]+a[3])/2
  if not groups or abs(y-groups[-1][0])>3:groups.append((y,[a]))
  else:groups[-1][1].append(a)
 return [' '.join(a[4] for a in sorted(g,key=lambda a:a[0])) for y,g in groups]
rows=[]; audit=[]; issues=[]
ages=['17-18','15-16','13-14','11-12','9-10','7-8','6U']
for yr,f in files.items():
 n=10 if yr<2010 else 7 if yr in [2012,2017,2018] else 5 if yr==2025 else 6
 d=fitz.open(base/f)
 for female,j in enumerate([n,n+1]):
  expected=10 if (female and yr!=2025) or (not female and yr<2008) else 9
  if female and yr==2025:expected=9
  sums=[0]*expected; total=None; count=0; us=0; bad=0
  for line in lines(d[j-1]):
   parts=line.split(); nums=[]
   while parts and re.fullmatch(r'[\d,]+|[-–—‐]',parts[-1]):
    v=parts.pop().replace(',',''); nums.insert(0,0 if v in '-–—‐' else int(v))
   label=' '.join(parts)
   if label.lower() in ['total','totals',''] and len(nums)==expected:total=nums;continue
   if not re.match(r'^(Atlantic|Central|Massachusetts|Michigan|Mid.American|Minnesota|Minnkota|New England|New York|Northern Plains|Pacific|Rocky|Southeastern|Canada)',label,re.I):continue
   if len(nums)!=expected:issues.append([f,j,'unparsed',line]);bad+=1;continue
   count+=1;sums=[a+b for a,b in zip(sums,nums)]
   if nums[0]!=sum(nums[1:]):issues.append([f,j,'row total discrepancy',line])
   if label.lower().startswith('canada'):continue
   m=re.fullmatch(r'(.*?)\s+((?:[EW]\.?\s+)?[A-Z]{2})',label)
   if not m:issues.append([f,j,'unrecognized geography',line]);bad+=1;continue
   district,state=m.groups(); state=state.replace('.',''); us+=1
   a=ages[-6:] if female else ages
   for age,v in zip(a,nums[-len(a):]):rows.append([f,j,yr,district,state,age,'Female' if female else 'All',v])
  k=6 if female else 7
  ok=total is not None and sums[-k:]==total[-k:]
  audit.append([f,j,'Female' if female else 'All',count,us,bad,ok,str(total[-k:] if total else None),str(sums[-k:])])
  print(yr,female,count,us,bad,ok, '' if ok else (total,sums))
print('ISSUES',issues)
pd.DataFrame(rows,columns=['Source','Page','Season_Start','District','State','Age_Group','Registration_Type','Players']).to_csv(base/'registration_extracted_2006_2026.csv',index=False)
pd.DataFrame(audit,columns=['Source','Page','Registration_Type','Rows_including_non_US','US_rows','Unparsed_rows','Youth_totals_reconcile','Published_youth','Extracted_youth']).to_csv(base/'registration_extraction_audit.csv',index=False)
pd.DataFrame(issues,columns=['Source','Page','Issue','Raw_row']).to_csv(base/'registration_extraction_issues.csv',index=False)
