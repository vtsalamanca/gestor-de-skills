"""Pure click proposal; no input, authorization or window verification."""
def click_step(x,y,pw,ph,w,h):
    if any(type(n) is not int for n in (x,y,pw,ph,w,h)) or min(pw,ph,w,h)<=0 or not (0<=x<pw and 0<=y<ph):
        raise ValueError('invalid geometry')
    a,b=round(x*w/pw),round(y*h/ph)
    if not (0<=a<w and 0<=b<h):raise ValueError('outside target')
    return dict(kind='click',x=a,y=b,button=1)
