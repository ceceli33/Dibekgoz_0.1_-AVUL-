from cell16 import init,cell,backward
def forward(p,x,train=False):
    return cell(p,x,train,12)
