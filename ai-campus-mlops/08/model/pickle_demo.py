"""pickle 은 여는 것만으로 코드를 실행한다. 확인한 뒤에 열어야 하는 까닭."""
import pickle


class Fake:
    """열릴 때 print 를 부르게 만든 파일."""
    def __reduce__(self):
        return print, ("모델을 열었을 뿐인데 이 줄이 실행됐다",)


data = pickle.dumps(Fake())
pickle.loads(data)
