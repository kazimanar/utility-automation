# xlsx sözlük sayfalarını data/*.csv'ye yazar (LF satır sonu; CRLF alan adlarını bozuyor).
import openpyxl,csv,sys,os
HERE=os.path.dirname(os.path.abspath(__file__))
src=sys.argv[1] if len(sys.argv)>1 else os.path.join(HERE,'..','docs','H2_takip_panosu_v1.xlsx')
dst=sys.argv[2] if len(sys.argv)>2 else os.path.join(HERE,'..','data')
wb=openpyxl.load_workbook(src)
for sh,fn in [('Tag_Sozlugu','tags'),('KPI_Yetenek','kpi_yetenek'),('Olcum_Boslugu','olcum_boslugu')]:
    with open(f'{dst}/{fn}.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        for r in wb[sh].iter_rows(values_only=True): w.writerow(['' if v is None else v for v in r])
