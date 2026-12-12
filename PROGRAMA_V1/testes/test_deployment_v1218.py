import sys, unittest, json
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import studio_deployment as d

class Deployment(unittest.TestCase):
    def test_versions(self):
        for v in (None,'latest','1.2.3;echo','../x','1.2','0.0.0','4.0.0\n'):
            with self.subTest(v=v),self.assertRaises(ValueError): d.valid_version(v)
        self.assertEqual(d.valid_version('4.0.0'),'4.0.0')
    def test_confirmation(self):
        for a,b in [('v28_install',{}),('v28_stop',{}),('v28_install',{'confirmed':True,'version':'4.0.0'})]:
            with self.subTest(a=a),self.assertRaises(ValueError):d.handle(a,b)
    def test_remote(self):
        for env in ({'DOCKER_HOST':'tcp://remote:2375'},{'DOCKER_CONTEXT':'remote'}):
            with patch.dict(d.os.environ,env,clear=True),patch.object(d,'docker') as mock:
                with self.assertRaises(ValueError):d.local()
                mock.assert_not_called()
    def test_occupied(self):
        with patch.object(d,'local'),patch.object(d,'inspect_container',return_value=None),patch.object(d,'occupied',return_value=True),patch.object(d,'volume') as v:
            with self.assertRaises(ValueError):d.install('4.0.0')
            v.assert_not_called()
    def test_install(self):
        with patch.object(d,'local'),patch.object(d,'inspect_container',return_value=None),patch.object(d,'occupied',return_value=False),patch.object(d,'volume'),patch.object(d,'docker') as m:
            d.install('4.0.0');args=m.call_args.args
            self.assertEqual(args[:2],('run','-d'));self.assertIn('127.0.0.1:1881:1880',args);self.assertIn('nodered/node-red:4.0.0',args);self.assertNotIn('--privileged',args);self.assertIn('no-new-privileges=true',args)
    def test_ownership(self):
        with patch.object(d,'docker',side_effect=['id',json.dumps([{'Name':'/'+d.NAME,'Config':{'Labels':{d.LABEL:'other'}}}])]):
            with self.assertRaises(ValueError):d.inspect_container()
    def test_volume(self):
        with patch.object(d,'docker',side_effect=[d.VOLUME,'other']) as m:
            with self.assertRaises(ValueError):d.volume()
            self.assertEqual(m.call_count,2)
    def test_configuration(self):
        obj={'Config':{'Image':d.IMAGE+':4.0.0'},'HostConfig':{'PortBindings':{'1880/tcp':[{'HostIp':'127.0.0.1','HostPort':'1881'}]}},'Mounts':[{'Type':'volume','Name':d.VOLUME,'Destination':'/data'}]}
        self.assertIs(d.verify_owned(obj,'4.0.0'),obj)
        with self.assertRaises(ValueError):d.verify_owned(obj,'4.0.1')
        for key,value in [('Privileged',True),('NetworkMode','host'),('Binds',['/tmp:/data']),('CapAdd',['ALL']),('PortBindings',{'1880/tcp':[{'HostIp':'0.0.0.0','HostPort':'1881'}]})]:
            with self.subTest(key=key),self.assertRaises(ValueError):d.verify_owned({**obj,'HostConfig':{**obj['HostConfig'],key:value}})
    def test_stop(self):
        with patch.object(d,'local'),patch.object(d,'inspect_container',return_value=None),patch.object(d,'docker') as m:
            with self.assertRaises(ValueError):d.stop()
            m.assert_not_called()
    def test_status_without_docker(self):
        with patch.object(d,'local',side_effect=ValueError('missing')),patch.object(d,'reachable',return_value=False):
            self.assertFalse(d.diagnostic()['docker']['available'])
if __name__=='__main__':unittest.main()
