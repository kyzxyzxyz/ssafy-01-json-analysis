from datetime import datetime  # 날짜와 시간을 처리하기 위한 라이브러리
import json  # JSON 파일을 처리하기 위한 라이브러리
from pathlib import Path  # 파일 경로를 처리하기 위한 라이브러리

# 월별 책 정보 모아보고 평균 가격 계산하기
# 아래에 전체 코드 작성

# 작업 시작: 11:52
#1. 요구사항 F111 - books_2000.json 존재 확인.

# current_path = Path.cwd()
current_path = Path(__file__).resolve().parent
#print(f"현재 위치: {current_path}")

def finding_file(filename: str = 'books_2000.json'):
    """
    현재 스크립트 위치 및 하위 디렉토리를 순회하며 파일을 찾아 JSON 딕셔너리/리스트로 반환합니다.
    """
    # 2. current_path 기준으로 filename과 일치하는 모든 파일 경로 탐색
    for found_path in current_path.rglob(filename):
        try:
            # 3. 하드코딩된 경로 대신, rglob이 찾아낸 절대 경로(found_path)를 그대로 열기
            with found_path.open('r', encoding='utf-8') as f:
                data = json.load(f)
                # print(f"성공적으로 읽음: {found_path}")
                return data  # 정상적으로 읽었으면 즉시 데이터 반환 및 함수 종료
                
        except json.JSONDecodeError:
            print(f"파일이 존재하지 않습니다: {finded_json}")
            #print(f"[경고] JSON 파싱 실패 (파일 손상 의심): {found_path}")
            return False
        except Exception as e:
            #print(f"[오류] 파일 읽기 실패 ({found_path}): {e}")
            return False

    # 4. for문이 끝날 때까지 파일을 찾지 못했거나, return 되지 않은 경우
    print(f"파일이 존재하지 않습니다: {finded_json}")
    return False
###################################################
#출판일 월별로 도서를 구분 // 코드를 생성 후 정상 작동 코드 검증.
#"pubDate": "2024-12-12",
#data - 책 딕셔너리가 모인 리스트.
#book -  책 딕셔너리. 변수들 중 "pubDate": "2024-12-12" 사용 예정임.
#고유 책 아이디는 "isbn13": "9788962194807" 으로 보임.
#분류.. 월별 키만 모아두는 리스트 12개? 이차원 리스트

#isbn13을 식별자로 사용함.
def parse_and_categorize_by_month(data_list):
    # 1월~12월 데이터를 담을 리스트 초기화
    # 인덱스와 월을 직관적으로 맞추기 위해 크기가 13인 리스트 생성 (인덱스 0은 사용하지 않음)
    if data_list == False:
        return False
    
    monthly_categorized = [[] for _ in range(13)]
    
    for data in data_list:
        try:
            # 1. 딕셔너리 타입 확인
            if not isinstance(data, dict):
                raise TypeError(f"예상치 않은 데이터 타입입니다. (받은 타입: {type(data).__name__})")
            
            # 2. 'pubDate' 키 존재 여부 확인
            if "pubDate" not in data:
                raise KeyError(f"'pubDate' 키가 존재하지 않습니다: {data}")
            
            pub_date_str = data["pubDate"]
            
            # 3. 빈 문자열 또는 None 체크
            if not pub_date_str:
                raise ValueError("날짜 데이터가 비어있습니다.")
            
            # 4. 문자열을 datetime 객체로 파싱 (YYYY-MM-DD 형식)
            parsed_date = datetime.strptime(pub_date_str, "%Y-%m-%d")
            
            # 5. 월(Month) 추출 (1 ~ 12)
            month = parsed_date.month

            # 6. 해당하는 월의 인덱스 리스트에 원본 데이터 추가 삽입
            monthly_categorized[month].append(data)
            #monthly_categorized[month].append(data.get('isbn13'))
            
        except ValueError as e:
            print(f"[ValueError] 날짜 파싱 실패 (잘못된 형식 또는 빈 값): {pub_date_str} - 상세: {e}")
        except KeyError as e:
            print(f"[KeyError] 데이터 누락: {e}")
        except TypeError as e:
            print(f"[TypeError] 타입 오류: {e}")
        except Exception as e:
            print(f"[Exception] 알 수 없는 오류 발생: {e}")
            
    return monthly_categorized

#########################################################


###############################################
# 1-4. 월별 도서 가격 합산하기
#"priceSales": 13500,
#"priceStandard": 15000,
def monthMoney(result):

    if result == False:
        return

    print("월별 평균 가격 및 도서 수:")

    for month in range(1, 13):
        if not result[month]: # 데이터가 없는 월은 패스
            continue
            
        total_sales = 0
        total_standard = 0
        titles = []
        gwun = len(result[month])
        # result[month] 안에는 원본 딕셔너리들이 통째로 들어있습니다.
        for data in result[month]: 
            # id나 인덱스로 다시 찾을 필요 없이 즉시 다른 키에 접근 가능!
            titles.append(data.get("title", "제목없음")) 
            
            # 가격 합산 (안전하게 get 사용)
            try:
                total_sales += int(data.get("priceSales", 0))
                total_standard += int(data.get("priceStandard", 0))
            except ValueError:
                pass # 숫자가 아닌 이상한 값이 들어있으면 무시
        avg_books = total_sales/gwun

        print(f"{month}월: 평균 가격 {avg_books:.2f}원 (총 {gwun}권)")


############################################
#호출부: 테스트
result = parse_and_categorize_by_month(finding_file())
#만약 데이터 없으면, False가 들어옴. 에러 출력 후 프로세스 종료.
monthMoney(result)

#테스트: 파일 미존재
#검토 결과: 성공
#결과: 파일이 존재하지 않습니다: C: ...

#테스트: 파일 존재
#검토 결과: 성공
#결과:
"""
월별 평균 가격 및 도서 수:
1월: 평균 가격 16202.50원 (총 132권)
2월: 평균 가격 16030.43원 (총 93권)
3월: 평균 가격 14643.14원 (총 156권)
4월: 평균 가격 16551.34원 (총 127권)
5월: 평균 가격 15271.88원 (총 117권)
6월: 평균 가격 20990.61원 (총 131권)
7월: 평균 가격 13564.70원 (총 134권)
8월: 평균 가격 16628.98원 (총 137권)
9월: 평균 가격 14838.22원 (총 180권)
10월: 평균 가격 18057.42원 (총 271권)
11월: 평균 가격 19008.96원 (총 318권)
12월: 평균 가격 16654.90원 (총 204권)
"""
