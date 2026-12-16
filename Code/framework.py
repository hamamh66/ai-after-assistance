"""H. Hamam. Draw the five-phase design and reporting checklist."""
def framework(output):
    from reportlab.pdfgen.canvas import Canvas
    from reportlab.lib.colors import HexColor
    c=Canvas(str(output),pagesize=(740,415),invariant=1)
    c.setAuthor('H. Hamam');c.setTitle('What remains after AI assistance?')
    ink,teal,red,ochre='#14314A','#006A62','#993D24','#855701'
    def box(x,y,w,h,bg):
        c.setFillColor(HexColor(bg));c.roundRect(x,y,w,h,5,fill=1,stroke=0)
    def label(x,y,s,sz=12,color=ink,bold=False):
        c.setFillColor(HexColor(color));c.setFont('Helvetica-Bold' if bold else 'Helvetica',sz)
        for j,part in enumerate(s.split('|')):c.drawCentredString(x,y-j*(sz+2),part)
    label(370,391,'What remains after AI assistance?',21,ink,True)
    for i,(t,d,col) in enumerate([('Baseline','before access',ink),('Assisted use','tool available',teal),('Removal','same session',red),('Interval','between tests',ink),('Follow-up','later assessment',ochre)]):
        x=114+i*125;box(x,321,120,52,col)
        label(x+60,351,t,14,'#FFFFFF',True);label(x+60,332,d,11,'#FFFFFF')
    for j,row in enumerate([['Learning','Prior score','Practice|with tutor','New items|without tutor','Other tools|used?','Retention|or transfer'],['Judgement','Initial answer','Advice accepted|or rejected','Independent|error detection','Other advice|available?','New uncued|decisions'],['Social|connection','Prior contact|and loneliness','Relief after|conversation','No direct|analogue','Continued|interaction?','Loneliness and|human contact']]):
        y=270-51*j
        box(2,y,108,46,'#DFEBF0')
        label(56,y+26 if j==2 else y+19,row[0],12,ink,True)
        for i,t in enumerate(row[1:]):
            box(114+i*125,y,120,46,'#F0F5F6')
            label(174+i*125,y+(26 if '|' in t else 19),t)
    label(370,140,'Record access during assessment separately from use between assessments.',14,ink,True)
    label(370,111,'Two decisions depend on the missing information',13,teal,True)
    label(370,91,'Does the tutor comparison survive a change of weights?   Can response totals establish a cue advantage?',13)
    for j,(letter,title) in enumerate(zip('AFTER',['Access|during testing','Follow-up time|and interval use','Target human|outcome','Estimand and|dependence','Reference|activity'])):
        x=2+j*148;box(x,4,143,65,teal)
        label(x+71,47,letter,18,'#FFFFFF',True);label(x+71,28,title,12,'#FFFFFF')
    c.save()
if __name__=='__main__':
    from pathlib import Path
    framework(Path(__file__).resolve().parents[1]/'Figures/framework.pdf')
