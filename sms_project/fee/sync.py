from api.serializers import FeeCategorySerializer,StudentFeeSerializer,FeeListSerializer,FeePaymentSerializer

SYNC_SERIALIZERS = {"FeeCategory":FeeCategorySerializer,
                    "StudentFee":StudentFeeSerializer,
                    "FeeList":FeeListSerializer,
                    "FeePayment":FeePaymentSerializer}