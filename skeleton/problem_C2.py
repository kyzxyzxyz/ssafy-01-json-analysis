import json  # JSON 파일을 처리하기 위한 라이브러리
from pathlib import Path  # 파일 경로를 처리하기 위한 라이브러리
###############################
import logging
from typing import List, Dict, Any, Union
from datetime import datetime
# 카테고리 데이터를 뽑아 JSON파일로 만들기
# 아래에 생성형 AI를 활용한 코드 작성

#요구사항 번호: F112
#C1 재활용
##############################################################
##############################################################
##############################################################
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

####################################################################################
####################################################################################
####################################################################################
#호출부: 테스트
result = parse_and_categorize_by_month(finding_file())
#만약 데이터 없으면, False가 들어옴. 에러 출력 후 프로세스 종료.
#C1 재활용
##############################################################
##############################################################
##############################################################
####################################################################################
####################################################################################
####################################################################################

# 로깅 설정 (실무에서는 print 대신 logging을 사용하여 추적성을 높입니다)
def categorize_and_export_books(
    data_source: Union[List[Dict[str, Any]], List[List[Dict[str, Any]]]], 
    output_filename: str = "category_books.json"
) -> bool:
    
    # 1. 데이터 평탄화 (Flatten)
    flat_data: List[Dict[str, Any]] = []
    for item in data_source:
        if isinstance(item, list):
            flat_data.extend([sub_item for sub_item in item if isinstance(sub_item, dict)])
        elif isinstance(item, dict):
            flat_data.append(item)
            
    if not flat_data:
        print("처리할 유효한 데이터가 존재하지 않습니다.")
        return False

    # 2. 카테고리별 분류 딕셔너리 초기화
    categorized_data: Dict[str, Any] = {}

    # 3. 데이터 파싱 및 분류
    for item in flat_data:
        try:
            cat_id = str(item.get("categoryId", "UNKNOWN_ID")).strip()
            cat_name = str(item.get("categoryName", "미분류")).strip()
            
            # 새로운 출력 구조 반영: cat_id를 키로 하고 name과 books 리스트를 내부에 생성
            if cat_id not in categorized_data:
                categorized_data[cat_id] = {
                    "name": cat_name,
                    "books": []
                }
                
            # price 처리: priceSales를 우선 적용하고 없으면 priceStandard, 둘 다 없으면 0
            price = item.get("priceSales")
            if price is None:
                price = item.get("priceStandard", 0)
                
            book_info = {
                "title": item.get("title", "제목 없음"),
                "author": item.get("author", "저자 미상"),
                "publisher": item.get("publisher", "출판사 미상"),
                "pubDate": item.get("pubDate", "출판일 미상"),
                "isbn": item.get("isbn13") or item.get("isbn", "ISBN 미상"),
                "price": price
            }
            
            categorized_data[cat_id]["books"].append(book_info)
            
        except Exception as e:
            print(f"데이터 파싱 중 오류 발생 (항목: {item.get('title', 'Unknown')}): {e}")
            continue

    # 4. JSON 파일 생성
    try:
        #output_path = Path(output_filename)
        output_path = current_path / output_filename
        with output_path.open('w', encoding='utf-8') as f:
            json.dump(categorized_data, f, ensure_ascii=False, indent=4)

        print(f"JSON 파일이 생성되었습니다: {output_filename}")
        #print(f"성공적으로 {len(flat_data)}권의 도서를 {len(categorized_data)}개의 카테고리로 분류하여 '{output_filename}'에 저장했습니다.")
        return True
        
    except Exception as e:
        print(f"파일 저장 중 오류 발생: {e}")
        return False
####################################################################################
####################################################################################
####################################################################################
# 검증 및 실행 파트
if result:
    is_success = categorize_and_export_books(result, "category_books.json")

    if is_success:
        output_path = current_path / "category_books.json"
        #print("\n[검증 완료] category_books.json 파일 내용 확인:")
        print(output_path.read_text(encoding='utf-8')[:500] + "\n... (생략)")

####################################################################################
####################################################################################
####################################################################################
#테스트: 파일 미존재
#검토 결과: 성공
#결과: 파일이 존재하지 않습니다: C: ...

#테스트: 파일 존재
#검토 결과: 성공
#결과:
"""
JSON 파일이 생성되었습니다: category_books.json

{
    "51071": {
        "name": "국내도서>소설/시/희곡>라이트 노벨>시드(Seed) 노벨",
        "books": [
            {
                "title": "나와 호랑이님 24 - Seed Novel",
                "author": "카넬 (지은이), 영인 (그림)",
                "publisher": "디앤씨미디어(주)(D&C미디어)",
                "pubDate": "2024-01-04",
                "isbn": "9791161456041",
                "price": 7650
            },
            {
                "title": "나와 호랑이님 9 - Seed Novel",
                "author": "카넬 (지은이), 영인 (그림)",
           
... (생략)
"""