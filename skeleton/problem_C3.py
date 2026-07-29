from pathlib import Path
import json
import shutil
from typing import Dict, Any
# 시리즈 정보가 있는 책들 끼리 묶기
# 아래에 생성형 AI를 활용한 코드 작성

#요구사항 F113
#Path 클래스 이용, data/series_items 디렉토리 내 모든 폴더, JSON 파일 순회.
#여러 폴더와 파일로 구성됨.
#각 폴더는 시리즈를 의미함.
##########################################################################################
def process_series_books(
    input_dir_path: str = "data/series_items", 
    output_filename: str = "series.json"
) -> bool:
    """
    지정된 디렉토리 내의 모든 JSON 파일을 순회하여 
    시리즈별로 도서 정보를 추출 및 병합하고 새로운 JSON 파일로 저장합니다.
    """
    
    # 4️⃣ pathlib을 활용한 디렉토리 및 파일 객체화
    base_dir = Path(input_dir_path)
    
    if not base_dir.exists():
        print(f"[오류] '{input_dir_path}' 디렉토리가 존재하지 않습니다.")
        return False

    series_data: Dict[str, Any] = {}
    total_files_processed = 0
    total_books_extracted = 0

    print(f"'{input_dir_path}' 디렉토리 탐색을 시작합니다...")

    # 4️⃣ rglob("*.json")을 사용하여 하위 폴더를 포함한 모든 JSON 파일 순회
    for json_file in base_dir.rglob("*.json"):
        try:
            with json_file.open('r', encoding='utf-8') as f:
                data = json.load(f)
                
            # JSON 데이터가 단일 객체일 수도, 리스트일 수도 있으므로 리스트로 통일(평탄화)
            items = data if isinstance(data, list) else [data]
            total_files_processed += 1
            
            # 5️⃣ 시리즈 정보 추출 및 리스트 병합
            for item in items:
                if not isinstance(item, dict):
                    continue
                    
                # seriesId가 없으면 시리즈물이 아닌 단행본으로 간주하고 건너뜀
                series_id = str(item.get("seriesInfo").get("seriesId", "")).strip()
                if not series_id or series_id.lower() == "none":
                    continue
                    
                series_name = str(item.get("seriesInfo").get("seriesName", "시리즈명 미상")).strip()
                
                # 새로운 출력 구조 반영: series_id를 키로 하고 name과 books 리스트를 내부에 생성
                if series_id not in series_data:
                    series_data[series_id] = {
                        "series_Id": series_id,
                        "seriesName": series_name,
                        "books": []
                    }
                
                # 가격 처리 (이전 대화 요구사항 반영)
                price = item.get("priceSales")
                if price is None:
                    price = item.get("priceStandard", 0)

                series_data[series_id]["books"].append(item)
                total_books_extracted += 1
        except:
            pass
        # except json.JSONDecodeError:
        #     print(f"  [경고] JSON 파싱 실패, 파일이 손상되었거나 형식이 맞지 않습니다. (파일: {json_file.name})")
        # except Exception as e:
        #     print(f"  [오류] 파일 처리 중 예외 발생 (파일: {json_file.name}): {e}")

    # 6️⃣ 데이터 검증 및 새로운 JSON 파일(series.json) 생성
    if not series_data:
        print("추출된 시리즈 데이터가 없습니다. (seriesId가 존재하는 데이터 없음)")
        return False
        
    try:
        output_path = Path(output_filename)
        with output_path.open('w', encoding='utf-8') as out_file:
            json.dump(series_data, out_file, ensure_ascii=False, indent=4)
            
        #print(f"\n[성공] 총 {total_files_processed}개의 파일을 순회했습니다.")
        #print(f"[성공] {total_books_extracted}권의 도서를 {len(series_data)}개의 시리즈로 병합하여 '{output_filename}'에 저장했습니다.")
        return True
        
    except Exception as e:
        print(f"파일 저장 중 오류 발생: {e}")
        return False
    
####################################################################################
####################################################################################
####################################################################################

# 4. 메인 함수 실행
current_path = Path(__file__).resolve().parent

# 스크립트 위치를 기준으로 입력 폴더와 출력 파일의 '절대 경로' 생성
target_input_dir = current_path / "data" / "series_items"
target_output_file = current_path / "series.json"

# 함수에 기본값 대신, 방금 만든 절대 경로를 인자로 명시적으로 전달!
is_success = process_series_books(
    input_dir_path=str(target_input_dir), 
    output_filename=str(target_output_file)
)

# 5. 결과 확인
try:
    if is_success:
        # 읽어올 때도 방금 생성한 절대 경로(target_output_file) 객체를 그대로 사용
        result_text = target_output_file.read_text(encoding='utf-8')
        print("모든 시리즈 데이터가 series.json 파일로 병합되었습니다.")
        # print(result_text[:500]) # 필요시 주석 해제해서 확인
except Exception as e:
    # 어떤 에러인지 파악하기 쉽게 Exception 원인을 같이 출력해주면 좋습니다.
    print(f"에러가 발생했습니다. 개발자를 소환하여 해결하세요... (상세 원인: {e})")

####################################################################################
####################################################################################
####################################################################################
#테스트
#검토 결과: 성공
#결과:
"""
'data/series_items' 디렉토리 탐색을 시작합니다...
모든 시리즈 데이터가 series.json 파일로 병합되었습니다.
"""

"""
{
    "1036021": {
        "series_Id": "1036021",
        "seriesName": "잠뜰TV 오리지널 추리 스토리북",
        "books": [
            {
                "title": "잠뜰TV 오리지널 추리 스토리북 1~2권 세트 - 전2권",
"""