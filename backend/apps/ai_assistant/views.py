import logging, uuid
from datetime import datetime, timezone
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from apps.businesses.models import Business
from apps.businesses.permissions import IsBusinessMember
from config.mongo import get_mongo_database
from .serializers import ChatRequestSerializer, ComplaintAnalysisSerializer
from .services import analyze_complaint, analyze_customer_interaction, generate_business_reply
from apps.knowledge_base.services import retrieve_business_context
logger=logging.getLogger(__name__)

class BusinessAIChatView(APIView):
    permission_classes=[IsAuthenticated,IsBusinessMember]
    def post(self,request,business_id):
      serializer=ChatRequestSerializer(data=request.data); serializer.is_valid(raise_exception=True)
      business=get_object_or_404(Business.objects.filter(is_active=True,memberships__user=request.user,memberships__is_active=True),id=business_id)
      payload=serializer.validated_data; conversation_id=str(payload.get("conversation_id") or uuid.uuid4()); now=datetime.now(timezone.utc)
      try:
        collection=get_mongo_database()["ai_conversations"]
        query={"conversation_id":conversation_id,"business_id":str(business.id),"user_id":str(request.user.id)}
        conversation=collection.find_one(query) or {**query,"messages":[],"created_at":now}
        sources = retrieve_business_context(business.id, payload["message"])
        answer=generate_business_reply(payload["message"],conversation["messages"],business.name,sources,payload.get("response_language", "auto"))
        try:
          interaction = analyze_customer_interaction(payload["message"])
        except Exception:
          logger.warning("Interaction metadata unavailable for business %s", business_id, exc_info=True)
          interaction = {"intent": "other", "sentiment": "Neutral", "summary": "", "urgency": "Medium", "needs_human_review": True}
        conversation["messages"].extend([{"role":"user","content":payload["message"],"created_at":now,"interaction":interaction},{"role":"assistant","content":answer,"created_at":now}])
        conversation["response_language"] = payload.get("response_language", "auto")
        conversation["messages"]=conversation["messages"][-40:]; conversation["updated_at"]=now
        collection.replace_one(query,conversation,upsert=True)
        return Response({"conversation_id":conversation_id,"reply":answer,"sources":[{"title":item["source"],"page":item["page"]} for item in sources],"interaction":interaction,"response_language":payload.get("response_language", "auto"),"created_at":now.isoformat()})
      except RuntimeError as exc: return Response({"detail":str(exc)},status=status.HTTP_503_SERVICE_UNAVAILABLE)
      except Exception:
        logger.exception("ResolveX AI chat failed for business %s",business_id)
        return Response({"detail":"AI chat is temporarily unavailable. Check server configuration and logs."},status=status.HTTP_502_BAD_GATEWAY)

class ComplaintAnalysisView(APIView):
    permission_classes=[IsAuthenticated,IsBusinessMember]
    def post(self,request,business_id):
      serializer=ComplaintAnalysisSerializer(data=request.data); serializer.is_valid(raise_exception=True)
      get_object_or_404(Business.objects.filter(is_active=True,memberships__user=request.user,memberships__is_active=True),id=business_id)
      try: return Response(analyze_complaint(serializer.validated_data["complaint"]))
      except RuntimeError as exc: return Response({"detail":str(exc)},status=status.HTTP_503_SERVICE_UNAVAILABLE)
      except Exception:
        logger.exception("ResolveX complaint analysis failed for business %s",business_id)
        return Response({"detail":"Complaint analysis is temporarily unavailable. Check server configuration and logs."},status=status.HTTP_502_BAD_GATEWAY)


class BusinessInteractionAnalyticsView(APIView):
    permission_classes=[IsAuthenticated,IsBusinessMember]
    def get(self,request,business_id):
      business=get_object_or_404(Business.objects.filter(is_active=True,memberships__user=request.user,memberships__is_active=True),id=business_id)
      try:
        collection=get_mongo_database()["ai_conversations"]
        conversations=list(collection.find({"business_id":str(business.id)}, {"messages":1,"response_language":1,"updated_at":1}))
        intents={}; sentiments={}; languages={}; customer_messages=0; assistant_messages=0; escalations=0
        for conversation in conversations:
          language=conversation.get("response_language","auto"); languages[language]=languages.get(language,0)+1
          for message in conversation.get("messages",[]):
            if message.get("role")=="user":
              customer_messages+=1
              meta=message.get("interaction",{})
              intent=meta.get("intent","unclassified"); intents[intent]=intents.get(intent,0)+1
              sentiment=meta.get("sentiment","Unknown"); sentiments[sentiment]=sentiments.get(sentiment,0)+1
              if meta.get("needs_human_review"): escalations+=1
            elif message.get("role")=="assistant": assistant_messages+=1
        return Response({"conversation_count":len(conversations),"customer_messages":customer_messages,"assistant_messages":assistant_messages,"human_review_flags":escalations,"intent_distribution":intents,"sentiment_distribution":sentiments,"language_distribution":languages})
      except Exception:
        logger.exception("Interaction analytics failed for business %s",business_id)
        return Response({"detail":"Interaction analytics are temporarily unavailable."},status=status.HTTP_503_SERVICE_UNAVAILABLE)
