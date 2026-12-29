import unittest, sqlite3
from datetime import date,timedelta
import rental_paperwork as rp
class RentalPaperworkTests(unittest.TestCase):
    def setUp(self):
        self.c=sqlite3.connect(":memory:")
        self.ex=lambda c,q,p=():c.execute(q,p)
        rp.init(self.c,self.ex)
        self.inv=rp.invite(self.c,self.ex,{"email":"customer@example.test"})
        self.ref=self.inv["reference"]
        self.uid=rp.invite_ref(self.c,self.ex,self.inv["token"])
        self.assertEqual(self.uid,self.ref)
    def test_full_mobile_lifecycle(self):
        day=(date.today()+timedelta(days=7)).isoformat()
        rp.application(self.c,self.ex,self.uid,{"name":"Test Renter","phone":"5550000000","billing_address":"Test billing","event_address":"Test venue","equipment":"Royal Wave Arch","start":day+"T12:00","end":day+"T21:00"})
        offer={"reference":self.ref,"action":"offer","rental":39999,"delivery":5000,"setup":15000,"tax":0,"deposit":50000,"daily_late":39999,
               "items":[{"name":"Curved upper section","quantity":3,"replacement":30000},{"name":"Fluted column","quantity":4,"replacement":25000}],
               "business_name":"T Dot Backdrops","business_address":"Test address","business_phone":"5550000000","business_email":"owner@example.test","representative":"Test Owner","cancellation":"Test terms","fulfilment":"Test delivery","payment_terms":"Test payment"}
        rp.owner_action(self.c,self.ex,offer)
        r=rp.records(self.c,self.ex,self.uid)[0];self.assertEqual(r["offer"]["total"],109999)
        with self.assertRaises(ValueError):rp.sign(self.c,self.ex,self.uid,{"reference":self.ref,"consent":True,"name":"Test Renter","digest":"wrong"})
        with self.assertRaises(ValueError):rp.sign(self.c,self.ex,"other",{"reference":self.ref,"consent":True,"name":"Test Renter","digest":rp.digest(r["offer"])})
        rp.sign(self.c,self.ex,self.uid,{"reference":self.ref,"consent":True,"name":"Test Renter","digest":rp.digest(r["offer"])})
        with self.assertRaises(ValueError):rp.sign(self.c,self.ex,self.uid,{"reference":self.ref,"consent":True,"name":"Test Renter","digest":rp.digest(r["offer"])})
        for action,counts in [("release",[3,4]),("return",[3,3])]:
            rp.owner_action(self.c,self.ex,{"reference":self.ref,"action":action,"counts":counts,"checks":{k:"OK" for k in rp.CHECKS},"representative":"Test Owner","notes":"One missing column" if action=="return" else "All present","repair":0,"missing":25000,"late":0})
            r=rp.records(self.c,self.ex,self.uid)[0]
            rp.sign(self.c,self.ex,self.uid,{"reference":self.ref,"consent":True,"name":"Test Renter","digest":rp.digest(r[action+"_record"])})
        r=rp.records(self.c,self.ex,self.uid)[0]
        self.assertEqual(r["state"],"returned")
        self.assertEqual(r["return_record"]["refund"],25000)
        self.assertEqual(r["return_record"]["outstanding"],0)
    def test_link_rotation(self):
        self.assertIsNone(rp.invite_ref(self.c,self.ex,"invalid"))
        self.assertEqual(rp.records(self.c,self.ex,"not-owner"),[])
        other=rp.reissue(self.c,self.ex,{"reference":self.ref})
        self.assertIsNone(rp.invite_ref(self.c,self.ex,self.inv["token"]))
        self.assertEqual(rp.invite_ref(self.c,self.ex,other["token"]),self.ref)
if __name__=="__main__":unittest.main()
