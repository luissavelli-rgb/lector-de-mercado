import sys;from figura import *
limpia();M=materiales();P=figura(True,M,.035,.018);P.rotation_euler=(0,0,math.radians(-16))
luz('key',(-7,-14,4),(0,0,-3),2600,(1,.93,.82),5);luz('ojos',(1,-12,0),(0,0,-1),500,(.8,.88,1),2.5)
luz('r1',(7,7,3),(0,0,-3),7500,(.55,.70,1),4);luz('r2',(-7,7,3),(0,0,-3),7500,(1,.85,.55),4)
camara((0,-30,-2),(0,0,-2.75),100);render('ella34.png',560,int(560*1.16),40)
