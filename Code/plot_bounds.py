"""H. Hamam | Vector rendering of the allocation sensitivity analysis."""
def draw(rows,output):
    from reportlab.pdfgen.canvas import Canvas
    from reportlab.lib.colors import HexColor
    canvas=Canvas(str(output),pagesize=(610,264),invariant=1)
    canvas.setAuthor('H. Hamam')
    canvas.setTitle('Participant allocation and decision accuracy')
    def txt(x,y,v,size=11,bold=False,center=False):
        canvas.setFillColor(HexColor('#14314A'))
        canvas.setFont('Helvetica-Bold' if bold else 'Helvetica',size)
        (canvas.drawCentredString if center else canvas.drawString)(x,y,str(v))
    def line(x,y,u,v,color='#A3B4C1',lw=.7):
        canvas.setStrokeColor(HexColor(color));canvas.setLineWidth(lw);canvas.line(x,y,u,v)
    txt(5,246,'Lower limit for the difference from no cue (percentage points)',13,True)
    for k,arm in enumerate(['Source','Warning','Both']):
        data=[r for r in rows if r[0]==arm]
        X=lambda j:34+194*k+1.78*j
        Y=lambda q:105+4.4*q
        txt(X(50),221,['Source only','Warning only','Both cues'][k],12,True,True)
        for y in [-10,0,10,20]:
            line(X(0),Y(y),X(100),Y(y),'#D6DEE6')
            if k==0:txt(4,Y(y)-4,y)
        path=canvas.beginPath()
        path.moveTo(X(0),Y(data[0][-2]))
        for r in data:path.lineTo(X(r[1]),Y(r[-2]))
        for r in reversed(data):path.lineTo(X(r[1]),Y(r[-1]))
        path.close()
        canvas.setFillColor(HexColor('#C6E5E2'));canvas.drawPath(path,stroke=0,fill=1)
        line(X(0),Y(0),X(100),Y(0),'#344E64',1)
        canvas.setDash(3,2);line(X(50),Y(-15),X(50),Y(24),'#52677B');canvas.setDash()
        for ix,col in [(-2,'#00766C'),(-1,'#9C4227')]:
            for a,b in zip(data,data[1:]):line(X(a[1]),Y(a[ix]),X(b[1]),Y(b[ix]),col,1.6)
        for j in [0,25,50,75,100]:txt(X(j),26,j,10,False,True)
    txt(307,5,'Incorrect answers (%)',11,True,True)
    canvas.save()
if __name__=='__main__':
    import csv
    from pathlib import Path
    root=Path(__file__).resolve().parents[1]
    with (root/'Derived/bounds.csv').open() as f:
        rows=[[r[0],*map(float,r[1:])] for r in list(csv.reader(f))[1:]]
    draw(rows,root/'Figures/bounds.pdf')
