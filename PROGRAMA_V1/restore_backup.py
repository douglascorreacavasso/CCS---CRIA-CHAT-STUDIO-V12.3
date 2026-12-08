"""Execute com o Studio fechado. Destino obrigatoriamente novo."""
import argparse
from studio_final import restore_backup
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('backup');p.add_argument('destino');a=p.parse_args();print(restore_backup(a.backup,a.destino))
