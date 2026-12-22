from math import *
import copy
import functools
import queue

def cevir(bolge):
    x=bolge.enlem
    y=bolge.boylam
    x=int((x-10)/20)
    y=int((y-10)/20)
    return x+50,y+50

def uncevir(x):
    return (x-50)*20+10

def kare(x):
    return x*x

bolgeler=[None, None, None, None, None]
bekle=[0, 0, 0, 0, 0]
#########################################################################################################
############################################# OTOYOL ####################################################
############################################# OTOYOL ####################################################
#########################################################################################################

class Cezeri(CezeriParent):
    def __init__(self, id = 0):
        super().__init__(id = id, keyboard = False, sensor_mode = DUZELTILMIS)
        #print(self.gnss.enlem, self.gnss.boylam)
        #sensor degiskenleri
        self.gnss_hata = False
        self.barometre_hata = False
        self.radar_hata = False
        self.lidar_hata = False
        self.manyetometre_hata = False
        self.motor_hata = False
        self.imu_hata = False
        self.inst_aci = self.manyetometre.veri
        self.inst_enlem = self.gnss.enlem
        self.inst_boylam = self.gnss.boylam
        self.inst_irtifa = self.barometre.irtifa
        self.imu_x = 0
        self.imu_y = 0
        self.imu_z = 0
        self.acisal_hiz = 0
        self.time = self.zaman()
        self.spoof_control = 0
        self.sapma_enlem = 0
        self.sapma_boylam = 0
        self.sapma_irtifa = 0
        self.arac_height = 3.8
        #sensor degiskenleri bitis
        self.kalkti = 0
        self.inecek = 0
        self.curhedef = None
        self.base = self.harita.bolge(self.inst_enlem, self.inst_boylam)
        self.amac = None
        self.irtifa = 250
        self.otoind = 0
        self.hedefotoind = 0
        self.otoyon = 0
        self.manevraind = 0

        #otoyol indeksi bulma
        baslangic = self.harita.bolge(self.inst_enlem, self.inst_boylam)
        hedef = self.hedefler[0].bolge
        self.otoind = self.find_otoind(baslangic)
        self.hedefotoind = self.find_otoind(hedef)
        """print("benim konum", self.inst_enlem, self.inst_boylam)
        print("otoyol konum", self.otoind, self.harita.otoyol_veri[self.otoind])
        print("hedef konum", hedef)
        print("hedef otoyol", self.hedefotoind, self.harita.otoyol_veri[self.hedefotoind])"""
        if self.otoind < self.hedefotoind:
            self.otoyon = 1
            self.irtifa = 310
        else:
            self.otoyon = -1
            self.irtifa = 270
        #NPC yon, otoyol indeksi hesaplama
        self.npcyon = []
        self.npcind = []
        self.hesapind = 0 #bu indeks her 5'e bolundugunde npcind tekrar hesaplanir
        for i in self.harita.arac_trafigi:
            if abs(i.y - 320) < 3:
                self.npcyon.append(1)
            else:
                self.npcyon.append(-1)
            npcbolge  = self.harita.bolge(i.x, i.z)
            self.npcind.append(self.find_otoind(npcbolge))
        
        #harita
        self.Harita=[]
        for i in range(-990,991,20):
            temp=[]
            for j in range(-990,991,20):
                temp.append(self.engelMi(self.harita.bolge(i,j)))
            self.Harita.append(temp)
        self.yavas_harita=[]
        for i in range(-990,991,20):
            temp=[]
            for j in range(-990,991,20):
                temp.append(self.harita.bolge(i,j).yavas_bolge)
            self.yavas_harita.append(temp)

    #----------------run----------------
    #----------------run----------------
    def run(self):
        super().run()
        #print("otoind", self.otoind)
        if(self.tamamlandi):
            #print("tamamlandi")
            return
        #print("otoind", self.otoind)
        self.sensor_hata()
        self.update_inst()
        arac_x = self.inst_enlem 
        arac_y = self.inst_boylam
        bolge = self.harita.bolge(arac_x, arac_y)

        #trafik hesaplama:
        self.hesapind = (self.hesapind+1)%10
        if not self.hesapind:
            for i in range(len(self.harita.arac_trafigi)):
                npcvector3 = self.harita.arac_trafigi[i]
                npcbolge = self.harita.bolge(npcvector3.x, npcvector3.z)
                potansiyelind = self.find_otoind(npcbolge)
                if potansiyelind >= 372:
                    #print(i, ". npc", self.npcind[i], self.npcyon[i])
                    continue 
                self.npcind[i] = potansiyelind
                #print(i, ". npc", self.npcind[i], self.npcyon[i])

        if self.inecek:
            self.inis(bolge.yukselti)
            return
        #kalk
        if self.kalkti==0:
            self.kalk(self.irtifa)
            return
        
        #trafik manevrasi
        for i in range(len(self.npcind)):
            npcvector3 = self.harita.arac_trafigi[i]
            npcbolge = self.harita.bolge(npcvector3.x, npcvector3.z)
            if self.npcyon[i] != self.otoyon:
                continue

            #gerisinde ise
            indfark = self.otoind - self.npcind[i]
            #print("npc: ", i, indfark)
            if indfark*self.otoyon <= 3 and indfark*self.otoyon > -1:
                print("npc ", i, "arkamda bana cok yakin")
                if self.manevraind < 60:
                    self.manevraind += 1
                    self.saga_git(HIZLI)
                    return
                else:
                    self.dur()
                    return
            #onunde ise
            elif indfark*self.otoyon >= -1 and indfark*self.otoyon <= 0:
                print("npc ", i, "onumde bana cok yakin")
                self.manevraind = 0
                self.dur()
                return

        if(self.otoind*self.otoyon > self.hedefotoind*self.otoyon):
            hedef = self.hedefler[0].bolge
            self.amac = "INIS"
            #isimiz bitecek
        else: 
            self.amac = "ZIYARET"
            hedef = self.harita.otoyol_veri[self.otoind]

        #if self.hedefe_don(hedef.enlem, hedef.boylam, arac_x, arac_y)>0.05:
        #    return
        
        #hedefe ulasma kontrolu ve ilerleme
        if abs(arac_x-hedef.enlem) <= 5 and abs(arac_y-hedef.boylam) <= 5:
            self.dur()
            if self.amac == "ZIYARET":
                self.otoind += self.otoyon
            elif self.amac == "INIS":
                self.inecek = True
        else:
            if self.hedefe_don(hedef.enlem, hedef.boylam, arac_x, arac_y)>0.1:
                return
            self.ileri_git(HIZLI)

    #----------------endofrun----------------
    #----------------endofrun----------------
                
    def find_otoind(self, bolge):
        ind = 0
        for i in self.harita.otoyol_veri:
            otoyolbolge = self.harita.bolge(i.enlem, i.boylam)
            #if abs(i.enlem - bolge.enlem)<10 and abs(i.boylam - bolge.boylam)<10:
            if otoyolbolge == bolge:
                break
            ind += 1
        return ind
    #kalkış     
    def kalk(self,height):
        self.yukari_git(HIZLI)
        if self.inst_irtifa>height-3:
            self.dur()
            self.kalkti=1
            return 1
        return 0
    #iniş
    def inis(self,height):
        yukseklik=self.inst_irtifa-height-self.arac_height
        #print("yerden yükseklik:",yukseklik)
        if (yukseklik<1.1):
            self.dur()
            """if self.sarj_et==2:
                if self.batarya.veri>=100:
                    self.sarj_et=0
                    self.kalkti=0"""
        elif yukseklik<8:
            self.asagi_git(YAVAS)
        else:
            self.asagi_git(HIZLI)
    
    #-----------------hedefe donme
    def hedefe_don(self,hedef_x,hedef_y,arac_x,arac_y):
        self.dur()
        self.acisal_hiz=0
        hedef_aci = atan2((hedef_y-arac_y),(hedef_x-arac_x))
        #my_aci=self.manyetometre.veri
        my_aci = self.inst_aci
        aci= hedef_aci - my_aci
        #print("yön:",self.manyetometre.veri)
        #print("aci:",aci)

        if aci<-pi:
            aci = aci+2*pi
        if aci>pi:
            aci = aci-2*pi

        #print("aci:",aci)
        if abs(aci) > 0.1:
            if abs(self.imu_x) > 1 or abs(self.imu_z) > 1:
                return 23
        
        self.don(aci)
        self.acisal_hiz = aci

        return abs(aci)

    #----------------------------------
    def engelMi(self,bolge):
        if bolge.yagmur:
            return 1
        if bolge.ruzgar:
            return 1
        if bolge.sis:
            return 1
        if bolge.ucusa_yasakli_bolge:
            return 1
        if bolge.yukselti > self.irtifa:
            return 1

        return 0
    #senor hata
    def sensor_hata(self):
        #gnss
        if self.gnss.hata or (self.gnss.enlem == 0 and self.gnss.boylam == 0 and self.gnss.irtifa == 0):
            self.gnss_hata = True
        else:
            self.gnss_hata = False
        #barometre
        if self.gnss.hata or self.barometre.irtifa == 0:
            self.barometre_hata = True
        else:
            self.barometre_hata =False
        #radar
        if self.radar.hata or self.radar.mesafe == 0:
            self.radar_hata = True
        else:
            self.radar_hata = False
        #lidar
        if self.lidar.hata or self.lidar.mesafe == 0:
            self.lidar_hata = True
        else:
            self.lidar_hata = True
        #manyetometre
        if self.manyetometre.hata or self.manyetometre.veri == 0:
            self.manyetometre_hata = True
        else:
            self.manyetometre_hata = False
        #imu
        if self.imu.hata or (self.imu.hiz.x == 0 and self.imu.hiz.y == 0 and self.imu.hiz.z == 0):
            self.imu_hata = True
        else:
            self.imu_hata = False
        #motor
        for i in range(len(self.motor.rpm)):
            if self.motor.hata[i] or self.motor.rpm[i] == 0:
                self.motor_hata = True

    #sensor verileri
    def update_inst(self):
        delta_zaman = self.zaman() - self.time
        self.time = self.zaman()
        control_irtifa = 0
        onceki_enlem = self.inst_enlem
        onceki_boylam = self.inst_boylam
        onceki_irtifa = self.inst_irtifa
        #spoof_control
        if not self.gnss_hata and (abs(self.gnss.enlem-(self.inst_enlem+self.sapma_enlem)) > 4 or abs(self.gnss.boylam-(self.inst_boylam+self.sapma_boylam)) > 4 or abs(self.gnss.irtifa-(self.inst_irtifa+self.sapma_irtifa)) > 4):
            self.sapma_enlem = self.gnss.enlem-self.inst_enlem
            self.sapma_boylam = self.gnss.boylam-self.inst_boylam
            self.sapma_irtifa = self.gnss.irtifa-self.inst_irtifa
            if(not self.imu_hata):
                self.sapma_enlem -= self.imu.hiz.x * delta_zaman
                self.sapma_boylam -= self.imu.hiz.z * delta_zaman
                self.sapma_irtifa -= self.imu.hiz.y * delta_zaman
            if(self.spoof_control):
                self.sapma_enlem = 0
                self.sapma_boylam = 0
                self.sapma_irtifa = 0
            self.spoof_control = not self.spoof_control
            #self.spoof_control = 1
        #pozisyon
        if(not self.barometre_hata):
            self.inst_irtifa = self.barometre.irtifa
        if(self.gnss_hata):
            self.inst_enlem = self.imu.hiz.x * delta_zaman + self.inst_enlem
            self.inst_boylam = self.imu.hiz.z * delta_zaman + self.inst_boylam
            self.inst_irtifa = self.imu.hiz.y * delta_zaman + self.inst_irtifa
        else:
            self.inst_enlem = self.gnss.enlem
            self.inst_boylam = self.gnss.boylam
            self.inst_irtifa = self.gnss.irtifa
            if(self.spoof_control):
                self.inst_enlem -= self.sapma_enlem
                self.inst_boylam -= self.sapma_boylam
                self.inst_irtifa -= self.sapma_irtifa
        #irtifa
        benim_bolgem = self.harita.bolge(self.inst_enlem, self.inst_boylam)
        if not self.lidar_hata and self.inst_irtifa<90:
            self.inst_irtifa = self.lidar.mesafe + benim_bolgem.yukselti + self.arac_height
        if not self.radar_hata and self.inst_irtifa<90:
            self.inst_irtifa = self.radar.mesafe + benim_bolgem.yukselti + self.arac_height
        if not self.barometre_hata:
            self.inst_irtifa = self.barometre.irtifa
        #aci
        if(self.manyetometre_hata):
            self.inst_aci = self.acisal_hiz * delta_zaman + self.inst_aci
        else:
            self.inst_aci = self.manyetometre.veri
        #imu
        self.imu_x = self.imu.hiz.x
        self.imu_y = self.imu.hiz.y
        self.imu_z = self.imu.hiz.z
        if self.imu_hata and delta_zaman:
            self.imu_x = (self.inst_enlem - onceki_enlem) / delta_zaman
            self.imu_y = (self.inst_irtifa - onceki_irtifa) /  delta_zaman
            self.imu_z = (self.inst_boylam - onceki_boylam) / delta_zaman

#########################################################################################################
############################################# ITFAIYE ###################################################
############################################# ITFAIYE ###################################################
#########################################################################################################

class Itfaiye(ItfaiyeParent):
    def __init__(self, id = 0):
        super().__init__(id = id, keyboard = False, sensor_mode = DUZELTILMIS)
        #print(self.gnss.enlem, self.gnss.boylam)
        #sensor degiskenleri
        """print("baslangica don?", self.baslangica_don)
        for i in self.harita.yangin_bolgeleri:
            print("yangin bolgesi", i)
        print(self.su_seviyesi)"""
        self.gnss_hata = False
        self.barometre_hata = False
        self.radar_hata = False
        self.lidar_hata = False
        self.manyetometre_hata = False
        self.motor_hata = False
        self.imu_hata = False
        self.inst_aci = self.manyetometre.veri
        self.inst_enlem = self.gnss.enlem
        self.inst_boylam = self.gnss.boylam
        self.inst_irtifa = self.barometre.irtifa
        self.imu_x = 0
        self.imu_y = 0
        self.imu_z = 0
        self.acisal_hiz = 0
        self.time = self.zaman()
        self.spoof_control = 0
        self.sapma_enlem = 0
        self.sapma_boylam = 0
        self.sapma_irtifa = 0
        self.arac_height = 3.8
        #sensor degiskenleri bitis
        self.kalkti = 0
        self.inecek = 0
        self.curhedef = None
        self.base = self.harita.bolge(self.inst_enlem, self.inst_boylam)

        self.amac = None
        self.irtifa = 250
        self.yanginind = 0
        self.sondur = 0
        self.bitti = False

        #harita
        self.Harita=[]
        for i in range(-990,991,20):
            temp=[]
            for j in range(-990,991,20):
                temp.append(self.engelMi(self.harita.bolge(i,j)))
            self.Harita.append(temp)
        self.yavas_harita=[]
        for i in range(-990,991,20):
            temp=[]
            for j in range(-990,991,20):
                temp.append(self.harita.bolge(i,j).yavas_bolge)
            self.yavas_harita.append(temp)

    #----------------run----------------
    #----------------run----------------
    def run(self):
        super().run()
        if(self.bitti):
            return
        self.sensor_hata()
        self.update_inst()
        arac_x = self.inst_enlem 
        arac_y = self.inst_boylam
        bolge = self.harita.bolge(arac_x, arac_y)

        if self.inecek:
            self.inis(bolge.yukselti)
            return
        #kalk
        if self.kalkti==0:
            self.kalk(self.irtifa)
            return

        if self.sondur:
            if bolge.yangin == True:
                self.su_ac(True)
            else:
                self.su_ac(False)
                self.sondur = 0
                #self.yanginind += 1
                #yangini sondurunce diziden o yangin silindiginden hep 0. yangina gidebiliriz
        
        #eger yeterli suyum yoksa geri don if'i eklenecek
        if(self.yanginind >= len(self.harita.yangin_bolgeleri)):
            hedef = self.base
            self.amac = "INIS"
            #isimiz bitmis
        else: 
            self.amac = "SONDUR"
            hedef = self.harita.yangin_bolgeleri[self.yanginind]

        if self.hedefe_don(hedef.enlem, hedef.boylam, arac_x, arac_y)>0.07:
            return
        
        #hedefe ulasma kontrolu ve ilerleme
        if abs(arac_x-hedef.enlem) <= 5 and abs(arac_y-hedef.boylam) <= 5:
            self.dur()
            if self.amac == "SONDUR":
                self.sondur = 1
            elif self.amac == "INIS":
                self.inecek = True
        else:
           self.ileri_git(HIZLI)

    #----------------endofrun----------------
    #----------------endofrun----------------
    #kalkış     
    def kalk(self,height):
        self.yukari_git(HIZLI)
        if self.inst_irtifa>height-3:
            self.dur()
            self.kalkti=1
            return 1
        return 0

    #iniş
    def inis(self,height):
        yukseklik=self.inst_irtifa-height-self.arac_height
        #print("yerden yükseklik:",yukseklik)
        if (yukseklik<1.1):
            self.dur()
            """if self.sarj_et==2:
                if self.batarya.veri>=100:
                    self.sarj_et=0
                    self.kalkti=0"""
        elif yukseklik<8:
            self.asagi_git(YAVAS)
        else:
            self.asagi_git(HIZLI)
    
    #-----------------hedefe donme
    def hedefe_don(self,hedef_x,hedef_y,arac_x,arac_y):
        self.dur()
        self.acisal_hiz=0
        hedef_aci = atan2((hedef_y-arac_y),(hedef_x-arac_x))
        #my_aci=self.manyetometre.veri
        my_aci = self.inst_aci
        aci= hedef_aci - my_aci
        #print("yön:",self.manyetometre.veri)
        #print("aci:",aci)

        if aci<-pi:
            aci = aci+2*pi
        if aci>pi:
            aci = aci-2*pi

        #print("aci:",aci)
        if abs(aci) > 0.07:
            if abs(self.imu_x) > 1 or abs(self.imu_z) > 1:
                return 23
        
        self.don(aci)
        self.acisal_hiz = aci

        return abs(aci)

    #----------------------------------
    def engelMi(self,bolge):
        if bolge.yagmur:
            return 1
        if bolge.ruzgar:
            return 1
        if bolge.sis:
            return 1
        if bolge.ucusa_yasakli_bolge:
            return 1
        if bolge.yukselti > self.irtifa:
            return 1

        return 0
    #senor hata
    def sensor_hata(self):
        #gnss
        if self.gnss.hata or (self.gnss.enlem == 0 and self.gnss.boylam == 0 and self.gnss.irtifa == 0):
            self.gnss_hata = True
        else:
            self.gnss_hata = False
        #barometre
        if self.gnss.hata or self.barometre.irtifa == 0:
            self.barometre_hata = True
        else:
            self.barometre_hata =False
        #radar
        if self.radar.hata or self.radar.mesafe == 0:
            self.radar_hata = True
        else:
            self.radar_hata = False
        #lidar
        if self.lidar.hata or self.lidar.mesafe == 0:
            self.lidar_hata = True
        else:
            self.lidar_hata = True
        #manyetometre
        if self.manyetometre.hata or self.manyetometre.veri == 0:
            self.manyetometre_hata = True
        else:
            self.manyetometre_hata = False
        #imu
        if self.imu.hata or (self.imu.hiz.x == 0 and self.imu.hiz.y == 0 and self.imu.hiz.z == 0):
            self.imu_hata = True
        else:
            self.imu_hata = False
        #motor
        for i in range(len(self.motor.rpm)):
            if self.motor.hata[i] or self.motor.rpm[i] == 0:
                self.motor_hata = True

    #sensor verileri
    def update_inst(self):
        delta_zaman = self.zaman() - self.time
        self.time = self.zaman()
        control_irtifa = 0
        onceki_enlem = self.inst_enlem
        onceki_boylam = self.inst_boylam
        onceki_irtifa = self.inst_irtifa
        #spoof_control
        if not self.gnss_hata and (abs(self.gnss.enlem-(self.inst_enlem+self.sapma_enlem)) > 4 or abs(self.gnss.boylam-(self.inst_boylam+self.sapma_boylam)) > 4 or abs(self.gnss.irtifa-(self.inst_irtifa+self.sapma_irtifa)) > 4):
            self.sapma_enlem = self.gnss.enlem-self.inst_enlem
            self.sapma_boylam = self.gnss.boylam-self.inst_boylam
            self.sapma_irtifa = self.gnss.irtifa-self.inst_irtifa
            if(not self.imu_hata):
                self.sapma_enlem -= self.imu.hiz.x * delta_zaman
                self.sapma_boylam -= self.imu.hiz.z * delta_zaman
                self.sapma_irtifa -= self.imu.hiz.y * delta_zaman
            if(self.spoof_control):
                self.sapma_enlem = 0
                self.sapma_boylam = 0
                self.sapma_irtifa = 0
            self.spoof_control = not self.spoof_control
            #self.spoof_control = 1
        #pozisyon
        if(not self.barometre_hata):
            self.inst_irtifa = self.barometre.irtifa
        if(self.gnss_hata):
            self.inst_enlem = self.imu.hiz.x * delta_zaman + self.inst_enlem
            self.inst_boylam = self.imu.hiz.z * delta_zaman + self.inst_boylam
            self.inst_irtifa = self.imu.hiz.y * delta_zaman + self.inst_irtifa
        else:
            self.inst_enlem = self.gnss.enlem
            self.inst_boylam = self.gnss.boylam
            self.inst_irtifa = self.gnss.irtifa
            if(self.spoof_control):
                self.inst_enlem -= self.sapma_enlem
                self.inst_boylam -= self.sapma_boylam
                self.inst_irtifa -= self.sapma_irtifa
        #irtifa
        benim_bolgem = self.harita.bolge(self.inst_enlem, self.inst_boylam)
        if not self.lidar_hata and self.inst_irtifa<90:
            self.inst_irtifa = self.lidar.mesafe + benim_bolgem.yukselti + self.arac_height
        if not self.radar_hata and self.inst_irtifa<90:
            self.inst_irtifa = self.radar.mesafe + benim_bolgem.yukselti + self.arac_height
        if not self.barometre_hata:
            self.inst_irtifa = self.barometre.irtifa
        #aci
        if(self.manyetometre_hata):
            self.inst_aci = self.acisal_hiz * delta_zaman + self.inst_aci
        else:
            self.inst_aci = self.manyetometre.veri
        #imu
        self.imu_x = self.imu.hiz.x
        self.imu_y = self.imu.hiz.y
        self.imu_z = self.imu.hiz.z
        if self.imu_hata and delta_zaman:
            self.imu_x = (self.inst_enlem - onceki_enlem) / delta_zaman
            self.imu_y = (self.inst_irtifa - onceki_irtifa) /  delta_zaman
            self.imu_z = (self.inst_boylam - onceki_boylam) / delta_zaman


#########################################################################################################
############################################# KARGO #####################################################
############################################# KARGO #####################################################
#########################################################################################################
class Kargo(KargoParent):
    def __init__(self, id = 0):
        super().__init__(id = id, keyboard = False, sensor_mode = DUZELTILMIS)
        #sensor degiskenleri
        self.gnss_hata = False
        self.barometre_hata = False
        self.radar_hata = False
        self.lidar_hata = False
        self.manyetometre_hata = False
        self.motor_hata = False
        self.imu_hata = False
        self.inst_aci = self.manyetometre.veri
        self.inst_enlem = self.gnss.enlem
        self.inst_boylam = self.gnss.boylam
        self.inst_irtifa = self.barometre.irtifa
        self.imu_x = 0
        self.imu_y = 0
        self.imu_z = 0
        self.acisal_hiz = 0
        self.time = self.zaman()
        self.spoof_control = 0
        self.sapma_enlem = 0
        self.sapma_boylam = 0
        self.sapma_irtifa = 0
        self.arac_height = 3.8
        #-----------------------------------
        self.sarj_et = 0
        #self.inis_sarj = 5.5
        self.inis_sarj = 20
        self.don_sarj = [0.0, 2.0, 2.4, 2.7, 2.9]
        self.duz_sarj = 1.5
        self.capraz_sarj = 2.1
        self.yavas_duz = 2.8
        self.yavas_capraz = 3.8
        #-----------------------------------
        self.cevrilmis_enlem  = 0
        self.cevrilmis_boylam = 0
        #-----------------------------------
        #self.yuksek_cnt = 0
        #self.yuksege_kalkti = True
        self.kalkti=0
        self.alcaldi = True
        self.nokta=0
        self._nokta=-1
        self.yon=3
        self.hedefim = ""
        self.hedef_bolge = None

        self.amac=None
        self.tesliminis = False
        self.irtifa = 56
        self.hedef_rota=[]

        self.Harita=[]
        for i in range(-990,991,20):
            temp=[]
            for j in range(-990,991,20):
                temp.append(self.engelMi(self.harita.bolge(i,j)))
            self.Harita.append(temp)
        self.yavas_harita=[]
        for i in range(-990,991,20):
            temp=[]
            for j in range(-990,991,20):
                temp.append(self.harita.bolge(i,j).yavas_bolge)
            self.yavas_harita.append(temp)

        self.Hedefler=[]
        for i in self.harita.teslimat_bolgeleri:
            self.Hedefler.append(i)
            self.Hedefler.append(self.harita.bolge(self.inst_enlem, self.inst_boylam))
        #print(id)
        #print(baslangic_bolge)
        #for i in self.Hedefler:
        #    print(i[0])
        #print("-------------------------------")
        #self.am=0
        #self.am2=0

    def run(self):
        super().run()
        #print("a")
        self.sensor_hata()
        self.update_inst()
        """for i in range(len(self.Hedefler)):
            if self.Hedefler[i][1]!=-1:
                self.Hedefler[i][0]=self.hedefler[self.Hedefler[i][1]]"""

        self.cevrilmis_enlem, self.cevrilmis_boylam = cevir(self.harita.bolge(self.inst_enlem, self.inst_boylam))
        #print(self.gnss.enlem, " :enlem: ", self.inst_enlem)
        #print(self.gnss.boylam, " :boylam: ", self.inst_boylam)
        #print(self.gnss.irtifa, " :irtifa: ", self.inst_irtifa)
        #print(self.manyetometre.veri, ":aci: ", self.inst_aci)
        if self.kalkti==0:
            self.kalk(self.irtifa)
            return
        arac_x = self.inst_enlem
        arac_y = self.inst_boylam
        arac_z = self.inst_irtifa
        arac_bolge = self.harita.bolge(arac_x,arac_y)
        #print(arac_bolge)
        if self.sarj_et==0:
            if self.acil_durum:
                #print(self.id,"hastane")
                if self.hedefim != "hastane":
                    self.hedef_bolge=self.hastane(arac_x,arac_y)
                    self.amac=INIS
                    self.hedef_rota=self.rota_bul(arac_bolge,self.hedef_bolge)
                    self.hedefim="hastane"
            elif self.motor_hata:
                #print(self.id,"motor hata")
                if self.hedefim != "motor_hata":
                    self.hedef_bolge=self.inis_yeri(arac_x,arac_y)
                    self.amac=INIS
                    self.hedef_rota=self.rota_bul(arac_bolge,self.hedef_bolge)
                    self.hedefim="motor_hata"
            else:
                #print(self.id,"hedef:",self.nokta)
                if self.hedefim != "hedef" or self.nokta != self._nokta or (self.hedefim == "hedef" and self.hedef_bolge != self.Hedefler[self.nokta]):
                    #self.hedef_bolge=self.Hedefler[self.nokta][0].bolge
                    self.hedef_bolge = self.Hedefler[self.nokta]
                    #self.hedef_bolge = self.harita.teslimat_bolgeleri[0]
                    print("hedef bolgem", self.hedef_bolge)
                    #self.amac=self.Hedefler[self.nokta][0].amac
                    if self.nokta % 2 == 0:
                        self.tesliminis = True
                    self.amac = INIS
                    if self.amac==INIS:
                        if self.sarj_yetersizMi(arac_bolge,None):
                            self.sarj_et=1
                    if self.amac==ZIYARET:
                        if self.sarj_yetersizMi(arac_bolge,self.Hedefler[self.nokta+1]):
                            self.sarj_et=1  
                    #print("sarj et:",self.sarj_et)
                    if self.sarj_et==0:
                        self.hedef_rota=self.rota_bul(arac_bolge,self.hedef_bolge)
                        self._nokta = self.nokta
                        self.hedefim="hedef"
        
        if self.sarj_et==1:
            self.hedef_bolge=self.sarj_istasyonu(arac_bolge,self.hedef_bolge,self.batarya.veri)
            self.amac=INIS
            self.hedef_rota=self.rota_bul(arac_bolge,self.hedef_bolge)
            self.sarj_et=2

        hedef_x=self.hedef_bolge.enlem
        hedef_y=self.hedef_bolge.boylam
        #print("HEDEF:",hedef_x,hedef_y,self.amac)
        #print("gnss:",arac_x,arac_y,arac_z)
        #print("len:",len(self.hedef_rota))

        if len(self.hedef_rota)==0:
            self.hedef_rota.append((hedef_x,hedef_y,0))
        if len(self.hedef_rota)>0:
            #print("rota:",self.hedef_rota[0][0],self.hedef_rota[0][1])
            self.yon=self.hedef_rota[0][2]
            if abs(arac_x-self.hedef_rota[0][0]) <= 5 and abs(arac_y-self.hedef_rota[0][1]) <= 5:
                self.hedef_rota.pop(0)
                cevrilmis_hedef_enlem = 0
                cevrilmis_hedef_boylam = 0
                if len(self.hedef_rota) > 0:
                    cevrilmis_hedef_enlem, cevrilmis_hedef_boylam = cevir(self.harita.bolge(self.hedef_rota[0][0], self.hedef_rota[0][1]))

        if not self.alcaldi:
            self.dur()
            self.alcal(self.irtifa)
            return

        if len(self.hedef_rota)>0:
            if self.hedefe_don(self.hedef_rota[0][0],self.hedef_rota[0][1],arac_x,arac_y)>0.07:
                return

        global bolgeler
        global bekle
        #print(bekle)
        if not self.tamamlandi:
            bolgeler[self.id-1]=(arac_bolge.enlem,arac_bolge.boylam)
        if self.tamamlandi:
            bolgeler[self.id-1]=None

        if len(self.hedef_rota)>0:
            t=0
            for i in range(5):
                if i==self.id-1:
                    continue
                rota_tuple=(self.hedef_rota[0][0],self.hedef_rota[0][1])
                if bolgeler[i]==rota_tuple:
                    if bekle[i]==0:
                        t=1
                    if bekle[i]==1:
                        self.guncelle(arac_bolge)
            bekle[self.id-1]=t
        if bekle[self.id-1]==1:
            #print("bekle")
            return
        #print("hedefim", hedef_x, hedef_y)
        if abs(arac_x-hedef_x) <= 5 and abs(arac_y-hedef_y) <= 5:
            self.dur()
            if self.amac == ZIYARET :
                self.nokta+=1
            else:
                self.inis(self.hedef_bolge.yukselti)
        else:
            if arac_bolge.yavas_bolge or self.harita.bolge(self.hedef_rota[0][0],self.hedef_rota[0][1]).yavas_bolge:
                #print("yavas")
                self.ileri_git(7)
            else:
                self.ileri_git(HIZLI)
    
    #senor hata
    def sensor_hata(self):
        #gnss
        if self.gnss.hata or (self.gnss.enlem == 0 and self.gnss.boylam == 0 and self.gnss.irtifa == 0):
            self.gnss_hata = True
        else:
            self.gnss_hata = False
        #barometre
        if self.gnss.hata or self.barometre.irtifa == 0:
            self.barometre_hata = True
        else:
            self.barometre_hata =False
        #radar
        if self.radar.hata or self.radar.mesafe == 0:
            self.radar_hata = True
        else:
            self.radar_hata = False
        #lidar
        if self.lidar.hata or self.lidar.mesafe == 0:
            self.lidar_hata = True
        else:
            self.lidar_hata = True
        #manyetometre
        if self.manyetometre.hata or self.manyetometre.veri == 0:
            self.manyetometre_hata = True
        else:
            self.manyetometre_hata = False
        #imu
        if self.imu.hata or (self.imu.hiz.x == 0 and self.imu.hiz.y == 0 and self.imu.hiz.z == 0):
            self.imu_hata = True
        else:
            self.imu_hata = False
        #motor
        for i in range(len(self.motor.rpm)):
            if self.motor.hata[i] or self.motor.rpm[i] == 0:
                self.motor_hata = True

    #sensor verileri
    def update_inst(self):
        delta_zaman = self.zaman() - self.time
        self.time = self.zaman()
        control_irtifa = 0
        onceki_enlem = self.inst_enlem
        onceki_boylam = self.inst_boylam
        onceki_irtifa = self.inst_irtifa
        #spoof_control
        if not self.gnss_hata and (abs(self.gnss.enlem-(self.inst_enlem+self.sapma_enlem)) > 4 or abs(self.gnss.boylam-(self.inst_boylam+self.sapma_boylam)) > 4 or abs(self.gnss.irtifa-(self.inst_irtifa+self.sapma_irtifa)) > 4):
            self.sapma_enlem = self.gnss.enlem-self.inst_enlem
            self.sapma_boylam = self.gnss.boylam-self.inst_boylam
            self.sapma_irtifa = self.gnss.irtifa-self.inst_irtifa
            if(not self.imu_hata):
                self.sapma_enlem -= self.imu.hiz.x * delta_zaman
                self.sapma_boylam -= self.imu.hiz.z * delta_zaman
                self.sapma_irtifa -= self.imu.hiz.y * delta_zaman
            if(self.spoof_control):
                self.sapma_enlem = 0
                self.sapma_boylam = 0
                self.sapma_irtifa = 0
            self.spoof_control = not self.spoof_control
            #self.spoof_control = 1
        #pozisyon
        if(not self.barometre_hata):
            self.inst_irtifa = self.barometre.irtifa
        if(self.gnss_hata):
            self.inst_enlem = self.imu.hiz.x * delta_zaman + self.inst_enlem
            self.inst_boylam = self.imu.hiz.z * delta_zaman + self.inst_boylam
            self.inst_irtifa = self.imu.hiz.y * delta_zaman + self.inst_irtifa
        else:
            self.inst_enlem = self.gnss.enlem
            self.inst_boylam = self.gnss.boylam
            self.inst_irtifa = self.gnss.irtifa
            if(self.spoof_control):
                self.inst_enlem -= self.sapma_enlem
                self.inst_boylam -= self.sapma_boylam
                self.inst_irtifa -= self.sapma_irtifa
        #irtifa
        benim_bolgem = self.harita.bolge(self.inst_enlem, self.inst_boylam)
        if not self.lidar_hata and self.inst_irtifa<90:
            self.inst_irtifa = self.lidar.mesafe + benim_bolgem.yukselti + self.arac_height
        if not self.radar_hata and self.inst_irtifa<90:
            self.inst_irtifa = self.radar.mesafe + benim_bolgem.yukselti + self.arac_height
        if not self.barometre_hata:
            self.inst_irtifa = self.barometre.irtifa
        #aci
        if(self.manyetometre_hata):
            self.inst_aci = self.acisal_hiz * delta_zaman + self.inst_aci
        else:
            self.inst_aci = self.manyetometre.veri
        #imu
        self.imu_x = self.imu.hiz.x
        self.imu_y = self.imu.hiz.y
        self.imu_z = self.imu.hiz.z
        if self.imu_hata and delta_zaman:
            self.imu_x = (self.inst_enlem - onceki_enlem) / delta_zaman
            self.imu_y = (self.inst_irtifa - onceki_irtifa) /  delta_zaman
            self.imu_z = (self.inst_boylam - onceki_boylam) / delta_zaman

    #haritayı güncelle
    def guncelle(self,arac_bolge):
        arac_x,arac_y=cevir(arac_bolge)
        temp = []
        #--------------------------------------------------------------------------------------------------#
        temp.append((arac_x+1,arac_y,self.Harita[arac_x+1][arac_y]))
        self.Harita[arac_x+1][arac_y]=int(self.harita.bolge(uncevir(arac_x+1),uncevir(arac_y)).trafik)
        
        temp.append((arac_x-1,arac_y,self.Harita[arac_x-1][arac_y]))
        self.Harita[arac_x-1][arac_y]=int(self.harita.bolge(uncevir(arac_x-1),uncevir(arac_y)).trafik)
        
        temp.append((arac_x,arac_y+1,self.Harita[arac_x][arac_y+1]))
        self.Harita[arac_x][arac_y+1]=int(self.harita.bolge(uncevir(arac_x),uncevir(arac_y+1)).trafik)
        
        temp.append((arac_x,arac_y-1,self.Harita[arac_x][arac_y-1]))
        self.Harita[arac_x][arac_y-1]=int(self.harita.bolge(uncevir(arac_x),uncevir(arac_y-1)).trafik)

        temp.append((arac_x+1,arac_y+1,self.Harita[arac_x+1][arac_y+1]))
        self.Harita[arac_x+1][arac_y+1]=int(self.harita.bolge(uncevir(arac_x+1),uncevir(arac_y+1)).trafik)
        
        temp.append((arac_x+1,arac_y-1,self.Harita[arac_x+1][arac_y-1]))
        self.Harita[arac_x+1][arac_y-1]=int(self.harita.bolge(uncevir(arac_x+1),uncevir(arac_y-1)).trafik)
        
        temp.append((arac_x-1,arac_y+1,self.Harita[arac_x-1][arac_y+1]))
        self.Harita[arac_x-1][arac_y+1]=int(self.harita.bolge(uncevir(arac_x-1),uncevir(arac_y+1)).trafik)
        
        temp.append((arac_x-1,arac_y-1,self.Harita[arac_x-1][arac_y-1]))
        self.Harita[arac_x-1][arac_y-1]=int(self.harita.bolge(uncevir(arac_x-1),uncevir(arac_y-1)).trafik)
        #--------------------------------------------------------------------------------------------------#
        self.hedef_rota=self.hedef_rota=self.rota_bul(arac_bolge,self.hedef_bolge)

        for i in temp:
            x=i[0]
            y=i[1]
            val=i[2]
            self.Harita[x][y]=val

    #en yakın hastaneyi bul
    def hastane(self,arac_x,arac_y):
        hedef_bolge=None
        dist=1000000000.0
        for bolge in self.harita.hastaneler:
            if kare(bolge.enlem-arac_x)+kare(bolge.boylam-arac_y)<dist:
                dist=kare(bolge.enlem-arac_x)+kare(bolge.boylam-arac_y)
                hedef_bolge=bolge
        return hedef_bolge

    #en yakın iniş bölgesini bul
    def inis_yeri(self,arac_x,arac_y):
        hedef_bolge=None
        dist=1000000000.0
        for i in range(-990,991,20):
            for j in range(-990,991,20):
                bolge=self.harita.bolge(i,j)
                i_x,i_y=cevir(bolge)
                if self.Harita[i_x][i_y]==0 and bolge.inilebilir:
                    if kare(bolge.enlem-arac_x)+kare(bolge.boylam-arac_y)<dist:
                        dist=kare(bolge.enlem-arac_x)+kare(bolge.boylam-arac_y)
                        hedef_bolge=bolge

        return hedef_bolge
        
    #kalkış     
    def kalk(self,height):
        self.yukari_git(HIZLI)
        if self.inst_irtifa>height-3:
            self.dur()
            self.kalkti=1
            #self.yuksege_kalkti =  1
            #self.yuksek_cnt = 0
            return 1
        return 0
    #yuksek istasyondan sonra alcalma
    def alcal(self,height):
        self.asagi_git(HIZLI)
        if self.inst_irtifa<height+7:
            self.dur()
            self.alcaldi = True
            return 1
        return 0
    #iniş
    def inis(self,height):
        yukseklik=self.inst_irtifa-height-self.arac_height
        #print("yerden yükseklik:",yukseklik)
        if (yukseklik<1.1 if self.hedefim != "motor_hata" else self.tamamlandi!=0):
            self.dur()
            if self.sarj_et==2:
                if self.batarya.veri>=100:
                    self.sarj_et=0
                    self.kalkti=0
            elif self.tesliminis:
                self.teslim_et()
                if not self.kargo_durumu:
                    self.tesliminis = False
                    self.kalkti = 0
                    self.nokta += 1
            elif self.nokta < len(self.Hedefler)-1:
                if self.kargo_durumu:
                    self.kalkti  = 0
                    self.nokta += 1
        elif yukseklik<8:
            self.asagi_git(YAVAS)
        else:
            self.asagi_git(HIZLI)
        

    #engel var mı
    def engelMi(self,bolge):
        if bolge.yagmur:
            return 1
        if bolge.ruzgar:
            return 1
        if bolge.sis:
            return 1
        if bolge.ucusa_yasakli_bolge:
            return 1
        if bolge.yukselti > self.irtifa:
            return 1

        return 0

    #hedefe dön
    def hedefe_don(self,hedef_x,hedef_y,arac_x,arac_y):
        self.dur()
        self.acisal_hiz=0
        hedef_aci = atan2((hedef_y-arac_y),(hedef_x-arac_x))
        #my_aci=self.manyetometre.veri
        my_aci = self.inst_aci
        aci= hedef_aci - my_aci
        #print("yön:",self.manyetometre.veri)
        #print("aci:",aci)

        if aci<-pi:
            aci = aci+2*pi
        if aci>pi:
            aci = aci-2*pi

        #print("aci:",aci)
        if abs(aci) > 0.07:
            if abs(self.imu_x) > 1 or abs(self.imu_z) > 1:
                return 23
        
        self.don(aci)
        self.acisal_hiz = aci

        return abs(aci)
    
    #Hedefleri zortla
    def zort(self,x,y):
        if x[0].amac==y[0].amac:
            if x[0].sira < y[0].sira:
                return -1
            else: 
                return 1
        else:
            if x[0].amac > y[0].amac:
                return -1
            else:
                return 1

    #en yakın hedefi bul
    """ def en_yakin_hedef(self,bolge,x):
        d=self.Bfs(bolge)
        bolge_x,bolge_y = cevir(bolge)
        j=-1
        mn=10000
        for i in range(x,len(self.Hedefler)-1):
            i_x,i_y=cevir(self.Hedefler[i][0].bolge)
            if d[0][i_x][i_y]<mn:
                mn=d[0][i_x][i_y]
                j=i
        return j"""


    #konumdan bfs at (artik dijkstra cunku priority queue)
    def Bfs(self,arac):
        arac_x,arac_y = cevir(arac)
        d=[[[10000 for i in range(100)] for j in range(100)] for k in range(2)]
        vis=[[0 for i in range(100)] for j in range(100)]
        q=queue.PriorityQueue()
        q.put((0, arac_x, arac_y, self.yon))
        while(not q.empty()):
            item=q.get()
            x=int(item[1])
            y=int(item[2])
            val=float(item[0])
            yon=int(item[3])
            #print(x,y,val,d[0][x][y])

            if vis[x][y]:
                continue
            vis[x][y]=1
            
            d[0][x][y] = val
            d[1][x][y] = yon

            if (x+1<100 and vis[x+1][y]!=1 and self.Harita[x+1][y]!=1):
                temp = val
                newYon = 3
                aci = abs(newYon-yon)
                if aci > 4:
                    aci = 8-aci
                temp += self.don_sarj[aci]
                if self.yavas_harita[x][y] or self.yavas_harita[x+1][y]:
                    temp += self.yavas_duz
                else:
                    temp += self.duz_sarj
                q.put((temp,x+1,y,newYon))
            if (y+1<100 and vis[x][y+1]!=1 and self.Harita[x][y+1]!=1):
                temp = val
                newYon = 1
                aci = abs(newYon-yon)
                if aci > 4:
                    aci = 8-aci
                temp += self.don_sarj[aci]
                if self.yavas_harita[x][y] or self.yavas_harita[x][y+1]:
                    temp += self.yavas_duz
                else:
                    temp += self.duz_sarj
                q.put((temp,x,y+1,newYon))
            if (x-1>=0 and vis[x-1][y]!=1 and self.Harita[x-1][y]!=1):
                temp = val
                newYon = 7
                aci = abs(newYon-yon)
                if aci > 4:
                    aci = 8-aci
                temp += self.don_sarj[aci]
                if self.yavas_harita[x][y] or self.yavas_harita[x-1][y]:
                    temp += self.yavas_duz
                else:
                    temp += self.duz_sarj
                q.put((temp,x-1,y,newYon))
            if (y-1>=0 and vis[x][y-1]!=1 and self.Harita[x][y-1]!=1):
                temp = val
                newYon = 5
                aci = abs(newYon-yon)
                if aci > 4:
                    aci = 8-aci
                temp += self.don_sarj[aci]
                if self.yavas_harita[x][y] or self.yavas_harita[x][y-1]:
                    temp += self.yavas_duz
                else:
                    temp += self.duz_sarj
                q.put((temp,x,y-1,newYon))
            if (x+1<100 and y+1<100 and vis[x+1][y+1]!=1 and self.Harita[x+1][y+1]!=1 and self.Harita[x+1][y]!=1 and self.Harita[x][y+1]!=1):
                temp = val
                newYon = 2
                aci = abs(newYon-yon)
                if aci > 4:
                    aci = 8-aci
                temp += self.don_sarj[aci]
                if self.yavas_harita[x][y] or self.yavas_harita[x+1][y+1]:
                    temp += self.yavas_duz
                else:
                    temp += self.duz_sarj
                q.put((temp,x+1,y+1,newYon))
            if (x+1<100 and y-1>=0 and vis[x+1][y-1]!=1 and self.Harita[x+1][y-1]!=1 and self.Harita[x+1][y]!=1 and self.Harita[x][y-1]!=1):
                temp = val
                newYon = 4
                aci = abs(newYon-yon)
                if aci > 4:
                    aci = 8-aci
                temp += self.don_sarj[aci]
                if self.yavas_harita[x][y] or self.yavas_harita[x+1][y-1]:
                    temp += self.yavas_duz
                else:
                    temp += self.duz_sarj
                q.put((temp,x+1,y-1,newYon))
            if (x-1>=0 and y+1<100 and vis[x-1][y+1]!=1 and self.Harita[x-1][y+1]!=1 and self.Harita[x-1][y]!=1 and self.Harita[x][y+1]!=1):
                temp = val
                newYon = 8
                aci = abs(newYon-yon)
                if aci > 4:
                    aci = 8-aci
                temp += self.don_sarj[aci]
                if self.yavas_harita[x][y] or self.yavas_harita[x-1][y+1]:
                    temp += self.yavas_duz
                else:
                    temp += self.duz_sarj
                q.put((temp,x-1,y+1,newYon))
            if (x-1>=0 and y-1>=0 and vis[x-1][y-1]!=1 and self.Harita[x-1][y-1]!=1 and self.Harita[x-1][y]!=1 and self.Harita[x][y-1]!=1):
                temp = val
                newYon = 6
                aci = abs(newYon-yon)
                if aci > 4:
                    aci = 8-aci
                temp += self.don_sarj[aci]
                if self.yavas_harita[x][y] or self.yavas_harita[x-1][y-1]:
                    temp += self.yavas_duz
                else:
                    temp += self.duz_sarj
                q.put((temp,x-1,y-1,newYon))
        return d

    #en yakın sarj istasyonu bul
    def sarj_istasyonu(self,hedef1,hedef2,sarj):
        dHedef1=self.Bfs(hedef1)
        dHedef2=self.Bfs(hedef2)
        hedef1_x,hedef1_y=cevir(hedef1)
        hedef2_x,hedef2_y=cevir(hedef2)

        sarj_bolgeler=[]
        for i in self.harita.sarj_istasyonlari:
            i_x,i_y=cevir(i)
            if i.yukselti>self.irtifa:
                if dHedef1[0][i_x][i_y]<=sarj-23:
                    sarj_bolgeler.append(i)
            else:
                if dHedef1[0][i_x][i_y]+self.inis_sarj<=sarj-23:
                    sarj_bolgeler.append(i)

        sarj_bolge=None
        mn=10000
        for i in sarj_bolgeler:
            i_x,i_y=cevir(i) 
            if dHedef2[0][i_x][i_y] < mn:
                sarj_bolge=i
                mn=dHedef2[0][i_x][i_y]
        
        return sarj_bolge

    #sarjım hedefe gitmeye yetiyor mu
    def sarj_yetersizMi(self,arac,hedef):
        if self.amac==INIS:
            d=self.Bfs(arac)
            hedef_x,hedef_y=cevir(self.hedef_bolge)
            if d[0][hedef_x][hedef_y]+self.inis_sarj>self.batarya.veri-23:
                return True
            else:
                return False
        else:
            d1=self.Bfs(arac)
            hedef_x,hedef_y=cevir(self.hedef_bolge)
            if d1[0][hedef_x][hedef_y]+self.inis_sarj>self.batarya.veri-23:
                return True
            yakin_sarj=self.sarj_istasyonu(self.hedef_bolge,hedef,self.batarya.veri-d1[0][hedef_x][hedef_y])
            if yakin_sarj==None:
                return True
            else:
                return False

    #hedefe giden rotayı bul
    def rota_bul(self,arac,hedef):
        d=self.Bfs(arac)
        
        x,y=cevir(hedef)
        #print(":",d[0][x][y])
        rota=[]
        while d[0][x][y]!=0:
            rota.append((uncevir(x),uncevir(y),d[1][x][y]))
            if d[1][x][y]==7:
                x+=1
            elif  d[1][x][y]==5:
                y+=1
            elif  d[1][x][y]==3:
                x-=1
            elif  d[1][x][y]==1:
                y-=1
            elif  d[1][x][y]==6:
                x+=1
                y+=1
            elif  d[1][x][y]==8:
                x+=1
                y-=1
            elif  d[1][x][y]==4:
                x-=1
                y+=1
            elif  d[1][x][y]==2:
                x-=1
                y-=1
        rota.reverse()
        #print(rota)
        return rota
        

#########################################################################################################
############################################# AMBULANS ##################################################
############################################# AMBULANS ##################################################
#########################################################################################################

class Ambulans(AmbulansParent):
    def __init__(self, id = 0):
        super().__init__(id = id, keyboard = False, sensor_mode = DUZELTILMIS)
        #print(self.gnss.irtifa)


    def run(self):
        super().run()
        #print(self.manyetometre.veri)


# Ana program
itfaiye_1 = Itfaiye(id=2)
kargo_1 = Kargo(id=3)
cezeri_1 = Cezeri(id=1)
while robot.is_ok():
    itfaiye_1.run()
    kargo_1.run()
    cezeri_1.run()
