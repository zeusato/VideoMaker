"""Chạy bằng Python và NumPy. Tạo đầu vào giả lập, không cần mở Blender hay tải BVH."""
import numpy as np
from follow import solve
from instinct import performance

def sample(a,b):
    t=np.arange(round(a*30),round(b*30))/30.
    u=t-a
    # Tín hiệu thử để tách phần chủ động với đáp ứng theo quán tính.
    step=2*np.pi*2*u
    x=1.23*u
    hip=np.column_stack((x,.02*np.sin(step/2),.55+.027*np.sin(step)))
    head=hip+np.column_stack((x*0+.67,.022*np.sin(step),.19+.017*np.sin(step-.9)))
    yaw=.28*np.sin(2*u)
    side=np.column_stack((-np.sin(yaw),np.cos(yaw),u*0))
    solution=solve(t,hip,head,yaw,side,.12*np.sin(.5*step))
    for k,q in solution.items():
        assert len(q)==len(t) and np.isfinite(q).all(), k
    return t,solution

if __name__=='__main__':
    clips=[sample(0,4),sample(8,12),sample(27,30)]
    for t,s in clips:
        print(f'{t[0]:.1f}s | {len(t)} frames | max yaw (deg)',
              np.round(np.degrees(np.max(abs(s['tail'][:,:,1]),axis=0)),1))
    t,q=clips[0]
    assert np.max(abs(q['ears'][:,0]-q['ears'][:,1]))>.05
    assert np.max(abs(q['bend']))>.01
    assert q['tongue'][52,0]<q['tongue'][23,0]
    assert performance(28.68)[-1]>.95
    t,q=clips[1]
    assert np.ptp(q['tail'][:,-1,1])>1.
    assert not np.allclose(q['tail'][:,-1,1], q['tail'][:,0,1])
    # Tua lại cảnh sau khi tính cảnh khác không đổi kết quả.
    again=sample(0,4)[1]
    for name,q in clips[0][1].items():np.testing.assert_allclose(again[name],q)
    print('OK')
