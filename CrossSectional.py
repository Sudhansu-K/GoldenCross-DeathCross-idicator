from datetime import datetime
from dateutil.relativedelta import relativedelta
import pandas as pd
import requests
import matplotlib.pyplot as pt
from shapely.geometry import LineString
import numpy as np
import math
import warnings
from pandas.errors import SettingWithCopyWarning
import sys
import os
import dotenv

dotenv.load_dotenv()
#search and retrieval of data through api with daily call limit of 250 and US based stock exchanged data
key = os.getenv('API_KEY')
name = input("Enter the name of the company : ")
url = f'https://financialmodelingprep.com/stable/search-name?query={name}&apikey={key}'
s = requests.get(url).json()
if len(s)==0:
    warnings.filterwarnings("ignore")
    sys.exit("no search results found")
print(s)
sr = pd.DataFrame(s)
pd.set_option("display.max_column",500)
pd.set_option("display.width",1000)
print("Best Matches\n",sr[['name','currency','exchange']])
tc = int(input("Enter the number associated with the company of your choice : "))
ticker = sr['symbol'].iloc[tc]
fyears=datetime.now()-relativedelta(years=40)
fouryears = datetime.now()-relativedelta(years=4)
yesterday = datetime.now()-relativedelta(days=1)
yesterday = yesterday.date()
fouryears = fouryears.date()
url = f'https://financialmodelingprep.com/stable//historical-price-eod/full?symbol={ticker}?from={fyears}&to={yesterday}&apikey={key}'
data = requests.get(url).json()
if 'Error Message' in data:
    warnings.filterwarnings("ignore")
    sys.exit(data['Error Message'])
sdata = pd.DataFrame(data['historical'])
sdata = sdata.iloc[::-1].reset_index(drop=True)
size = sdata.shape
sdata['date']=pd.to_datetime(sdata['date'])    

warnings.simplefilter(action='ignore',category=FutureWarning)
warnings.simplefilter(action='ignore',category=(SettingWithCopyWarning))
warnings.simplefilter(action="ignore", category=DeprecationWarning)

#finding 50 day moving average and 200 day moving average
def mov_avg(w):
    ma=[0]*(size[0]-w+1)
    dma=[0]*(size[0]-w+1)
    for i in range(size[0]-w+1):
        ma[i]=np.sum(sdata.iloc[0+i:w+i,4])/w
        dma[i]=sdata['date'].iloc[i+w-1]
        dma[i]=(dma[i]-sdata['date'].iloc[0]).days
    return pd.DataFrame({'date':dma,'close':ma})


mavg2=mov_avg(50)
mavg5=mov_avg(200)
mavg2=mavg2.iloc[200-50:mavg2.shape[0],:].reset_index(drop=True)
ditx=[];dity=[]
gitx=[];gity=[]

#find the intersection point (golden cross and death cross through function modules)
for i in range(mavg5.shape[0]):
    if i==0:
        x2_1=mavg2['date'].iloc[i]
        y2_1=mavg2['close'].iloc[i]
        x5_1=mavg5['date'].iloc[i]
        y5_1=mavg5['close'].iloc[i]
        continue
    else:
        x2_2=mavg2['date'].iloc[i]
        y2_2=mavg2['close'].iloc[i]
        x5_2=mavg5['date'].iloc[i]
        y5_2=mavg5['close'].iloc[i]
        if y2_1>y5_1 and y2_2<y5_2:
            m2_line=LineString([[x2_1,y2_1],[x2_2,y2_2]])
            m5_line=LineString([[x5_1,y5_1],[x5_2,y5_2]])
            itp=m2_line.intersection(m5_line)
            vitp=itp.x,itp.y
            ditx.append(vitp[0])
            dity.append(vitp[1])
            x2_1=x2_2;y2_1=y2_2
            x5_1=x5_2;y5_1=y5_2
        elif y2_1<y5_1 and y2_2>y5_2:
            m2_line=LineString([[x2_1,y2_1],[x2_2,y2_2]])
            m5_line=LineString([[x5_1,y5_1],[x5_2,y5_2]])
            itp=m2_line.intersection(m5_line)
            vitp=itp.x,itp.y
            gitx.append(vitp[0])
            gity.append(vitp[1])
            x2_1=x2_2;y2_1=y2_2
            x5_1=x5_2;y5_1=y5_2
        else:
            x2_1=x2_2;y2_1=y2_2
            x5_1=x5_2;y5_1=y5_2
            continue

#conversion of int days in datetime type after calculation for it be plotted
for i in range(mavg2.shape[0]):
    mavg2['date'].iloc[i] = sdata['date'].iloc[0]+relativedelta(days=float(mavg2['date'].iloc[i]))
    
for i in range(mavg5.shape[0]):
    mavg5['date'].iloc[i] = sdata['date'].iloc[0]+relativedelta(days=float(mavg5['date'].iloc[i]))

for i in range(len(gitx)):
    gitx[i] = sdata['date'].iloc[0]+relativedelta(days=float(gitx[i]))

for i in range(len(ditx)):
    ditx[i] = sdata['date'].iloc[0]+relativedelta(days=float(ditx[i]))

fpe=[]
yesterday=pd.to_datetime(yesterday)
if gitx[-1]>ditx[-1]:
    ind=[i for i in range(sdata.shape[0]) if sdata['date'].iloc[i] > gitx[-1]]
    li=sdata.iloc[ind[0]-30:size[0],:]
    tgitx=list(gitx)
    tgitx.remove(tgitx[-1])
    if gitx[0]>ditx[0]:
       c=1
    else:
       c=0
    for i in tgitx:
       if c==len(ditx):
           break
       ti=i+relativedelta(months=3)
       if ti>=ditx[c]:
          fpe.append(i)
       c=c+1
    probability=((len(gitx)-1)-len(fpe))/(len(gitx)-1) * 100
    if gitx[-1]>yesterday-relativedelta(months=3):
        print(f"Based on technical analysis the last known indicator was Golden Cross on {gitx[-1].replace(microsecond=0,nanosecond=0)} \nHence there is {'{0:.3f}'.format(probability)}% probability of uptrend in the coming 3 months")
    else:
        pp=(sdata['close'].iloc[-1]-sdata['close'].iloc[ind[0]])/sdata['close'].iloc[-1]*100
        if pp>0:
            print(f"The last known cross was Golden cross which was {int((yesterday-gitx[-1]).days/30)} months ago \nAs of yesterday there is {'{0:.3f}'.format(pp)}% increase in price since the Golden cross with the peak price being {np.max(li['close'])} USD")
        else:
            print(f"The last known cross was Golden cross which was {int((yesterday-gitx[-1]).days/30)} months ago \nWith peak price reaching {np.max(li['close'])} USD \nBut as As of yesterday there is {pp}% decrease in price meaning is uptrend might be coming to an end")
    ind2=[i for i in range(mavg2.shape[0]) if mavg2['date'].iloc[i] > gitx[-1]]
    lim2=mavg2.iloc[ind2[0]-30:size[0],:]
    ind5=[i for i in range(mavg5.shape[0]) if mavg5['date'].iloc[i] > gitx[-1]]
    lim5=mavg5.iloc[ind5[0]-30:size[0],:]
    warnings.simplefilter(action="ignore", category=DeprecationWarning)
    f=pt.figure()
    f.set_figwidth(22)

    up=li[li.close>=li.open]
    down=li[li.close<li.open]
    col1='red'
    col2='green'
    width=0.9
    width2=0.05
    pt.bar(up.date, up.close-up.open,width,bottom=up.open,color=col1)
    pt.bar(up.date, up.high-up.close,width2,bottom=up.close,color=col1)
    pt.bar(up.date, up.low-up.open,width2,bottom=up.open,color=col1)

    pt.bar(down.date, down.close-down.open,width,bottom=down.open,color=col2)
    pt.bar(down.date, down.high-down.open,width2,bottom=down.open,color=col2)
    pt.bar(down.date, down.low-down.close,width2,bottom=down.close,color=col2)

    pt.xticks(rotation=70,ha='right')
    pt.plot(lim2['date'],lim2['close'],'g:',label="50-day moving average")
    pt.plot(lim5['date'],lim5['close'],'r:',label="200-day moving average")
    pt.legend()
    pt.scatter(gitx[-1],gity[-1],color='c',label="Golden Cross[uptrend]")
    pt.legend()
    pt.title("Last found cross section")
    pt.ylabel("Price in USD")
    pt.xlabel("Time")
    pt.show()
    pt.close()
else:
    ind=[i for i in range(sdata.shape[0]) if sdata['date'].iloc[i] > ditx[-1]]
    li=sdata.iloc[ind[0]-30:size[0],:]
    tditx=list(ditx)
    tditx.remove(tditx[-1])
    if ditx[0]>gitx[0]:
       c=1
    else:
       c=0
    for i in tditx:
       if c==len(gitx):
           break
       ti=i+relativedelta(months=3)
       if ti>=gitx[c]:
          fpe.append(i)
       c=c+1
    probability=((len(ditx)-1)-len(fpe))/(len(ditx)-1) * 100
    if ditx[-1]>yesterday-relativedelta(months=3):
        print(f"Based on technical analysis the last known indicator was Death Cross on {ditx[-1].replace(microsecond=0,nanosecond=0)} \nHence there is {'{0:.3f}'.format(probability)}% probability of downtrend in the coming 3 months")
    else:
        pp=(sdata['close'].iloc[ind[0]]-sdata['close'].iloc[-1])/sdata['close'].iloc[ind[0]]*100
        if pp>0:
            print(f"The last known cross was Death cross which was {int((yesterday-ditx[-1]).days/30)} months ago \nWith a {'{0:.3f}'.format(pp)}% decrease in price since the Death cross with prices dropping to the lowest of {np.min(li['close'])} USD")
        else:
            print(f"The last known cross was Death cross which was {int((yesterday-ditx[-1]).days/30)} months ago \nWith price dropping upto lowest of {np.max(li['close'])} USD \nBut as As of yesterday there is {pp}% increase in price meaning is downtrend might be coming to an end")
    ind2=[i for i in range(mavg2.shape[0]) if mavg2['date'].iloc[i] > ditx[-1]]
    lim2=mavg2.iloc[ind2[0]-30:size[0],:]
    ind5=[i for i in range(mavg5.shape[0]) if mavg5['date'].iloc[i] > ditx[-1]]
    lim5=mavg5.iloc[ind5[0]-30:size[0],:]
    warnings.simplefilter(action="ignore", category=DeprecationWarning)

    f=pt.figure()
    f.set_figwidth(22)

    up=li[li.close>=li.open]
    down=li[li.close<li.open]
    col1='red'
    col2='green'
    width=0.9
    width2=0.05
    pt.bar(up.date, up.close-up.open,width,bottom=up.open,color=col1)
    pt.bar(up.date, up.high-up.close,width2,bottom=up.close,color=col1)
    pt.bar(up.date, up.low-up.open,width2,bottom=up.open,color=col1)

    pt.bar(down.date, down.close-down.open,width,bottom=down.open,color=col2)
    pt.bar(down.date, down.high-down.open,width2,bottom=down.open,color=col2)
    pt.bar(down.date, down.low-down.close,width2,bottom=down.close,color=col2)

    pt.xticks(rotation=70,ha='right')
    pt.plot(lim2['date'],lim2['close'],'g:',label="50-day moving average")
    pt.plot(lim5['date'],lim5['close'],'r:',label="200-day moving average")
    pt.scatter(ditx[-1],dity[-1],color='r',label="Death Cross[downtrend]")

    pt.title("Last found cross section")
    
    pt.ylabel("Price in USD")
    pt.xlabel("Time")
    pt.show()
    pt.close()

f1=pt.figure()
f1.set_figwidth(22)
sdata['date']=pd.to_datetime(sdata['date'])
fouryears=pd.to_datetime(fouryears)

year4data=[i for i in range(sdata.shape[0]) if sdata['date'].iloc[i] > fouryears]
year4data=sdata.iloc[year4data[0]:sdata.shape[0],:]
year4mavg2=[i for i in range(mavg2.shape[0]) if mavg2['date'].iloc[i] > fouryears]
year4mavg2=mavg2.iloc[year4mavg2[0]:mavg2.shape[0],:]
year4mavg5=[i for i in range(mavg5.shape[0]) if mavg5['date'].iloc[i] > fouryears]
year4mavg5=mavg5.iloc[year4mavg5[0]:mavg5.shape[0],:]
year4=[i for i in range(len(gitx)) if gitx[i] > fouryears]
if len(year4)!=0:
    year4gitx=gitx[year4[0]:len(gitx)]
    year4gity=gity[year4[0]:len(gitx)]
    pt.scatter(year4gitx,year4gity,color='c')
year4=[i for i in range(len(ditx)) if ditx[i] > fouryears]
if len(year4)!=0:
    year4ditx=ditx[year4[0]:len(ditx)]
    year4dity=dity[year4[0]:len(ditx)]
    pt.scatter(year4ditx,year4dity,color='r')

pt.plot(year4data['date'],year4data['close'],'k')
pt.xticks(rotation=70,ha='right')

pt.plot(year4mavg2['date'],year4mavg2['close'],'g:')

pt.plot(year4mavg5['date'],year4mavg5['close'],'r:')

pt.legend(["Golden Cross[uptrend]","Death cross[downtrend]","Stock exchange","50-day moving average","200-day moving average"])
pt.title("Last 4 year data")
pt.ylabel("Price in USD")
pt.xlabel("Time")
pt.show()
pt.close()