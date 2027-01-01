from motor import init,cell,backward
def forward(p,x,train=False):
    return cell(p,x,train,"learned")
