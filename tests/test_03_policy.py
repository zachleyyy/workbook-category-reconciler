import unittest
from workflow import reconcile
class Policy(unittest.TestCase):
    def test_explicit_update_policy_and_review_exceptions(self):
        rows=[{'employee_id':' ax1 ','category':'Old','note':'keep'},{'employee_id':'AX2','category':None},{'employee_id':'AX3','category':None},{'employee_id':'AX4','category':'Old'},{'employee_id':'AX5','category':None},{'employee_id':'AX5','category':None},{'employee_id':None,'category':None}]
        src=[{'employee_id':'AX1','category':'New'},{'employee_id':'AX3','category':'Unknown'},{'employee_id':'AX4','category':'New'},{'employee_id':'AX4','category':'Other'}]
        policy={'allowed_categories':['New'],'update_existing':False}
        out,audit=reconcile(rows,src,policy)
        self.assertEqual([x['status'] for x in audit],['existing_preserved','unmatched','category_not_allowed','conflict','duplicate_target','duplicate_target','missing_id'])
        self.assertEqual(rows,out)
        policy['update_existing']=True
        out,audit=reconcile(rows,src,policy)
        self.assertEqual(out[0],{'employee_id':' ax1 ','category':'New','note':'keep'})
        self.assertEqual(rows[0]['category'],'Old')
        for bad in [{},{'allowed_categories':[],'update_existing':True},{'allowed_categories':['New'],'update_existing':'yes'}]:
            with self.assertRaises(ValueError): reconcile(rows,src,bad)
