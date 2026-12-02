# Minimal pygame.Rect substitute ONLY for headless verification when pygame absent.
class Rect:
    def __init__(self,x,y,w,h): self.x,self.y,self.w,self.h=map(int,(x,y,w,h))
    width=property(lambda s:s.w,lambda s,v:setattr(s,"w",int(v)))
    height=property(lambda s:s.h,lambda s,v:setattr(s,"h",int(v)))
    left=property(lambda s:s.x,lambda s,v:setattr(s,"x",int(v)))
    right=property(lambda s:s.x+s.w,lambda s,v:setattr(s,"x",int(v)-s.w))
    top=property(lambda s:s.y,lambda s,v:setattr(s,"y",int(v)))
    bottom=property(lambda s:s.y+s.h,lambda s,v:setattr(s,"y",int(v)-s.h))
    centerx=property(lambda s:s.x+s.w//2)
    centery=property(lambda s:s.y+s.h//2)
    topleft=property(lambda s:(s.x,s.y),lambda s,v:(setattr(s,"x",int(v[0])),setattr(s,"y",int(v[1]))))
    def copy(self): return Rect(self.x,self.y,self.w,self.h)
    def inflate(self,w,h): return Rect(self.x-w//2,self.y-h//2,self.w+w,self.h+h)
    def colliderect(self,o): return self.w>0 and self.h>0 and o.w>0 and o.h>0 and self.left<o.right and self.right>o.left and self.top<o.bottom and self.bottom>o.top
