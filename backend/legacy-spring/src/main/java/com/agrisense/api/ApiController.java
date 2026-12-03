package com.agrisense.api;
import com.agrisense.farms.*;
import jakarta.validation.Valid;
import jakarta.validation.constraints.*;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.*;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.client.RestClient;
import java.math.BigDecimal;
import java.util.*;
@RestController @RequestMapping("/api/v1")
@CrossOrigin(origins={"http://localhost:5173","http://localhost:4173"})
public class ApiController {
 private final FarmRepository farms; private final RestClient ai;
 public ApiController(FarmRepository farms,@Value("${ai.service-url}") String aiUrl){this.farms=farms;this.ai=RestClient.builder().baseUrl(aiUrl).build();}
 @GetMapping("/health") public Map<String,Object> health(){return Map.of("status","UP","service","AgriSense backend");}
 @GetMapping("/crops") public List<Map<String,String>> crops(){return List.of(Map.of("name","Rice","localName","వరి"),Map.of("name","Cotton","localName","పత్తి"),Map.of("name","Chilli","localName","మిరప"),Map.of("name","Maize","localName","మొక్కజొన్న"));}
 @GetMapping("/farms") public List<Farm> listFarms(){return farms.findByDeletedAtIsNullOrderByCreatedAtDesc();}
 @PostMapping("/farms") public ResponseEntity<Farm> createFarm(@Valid @RequestBody FarmRequest req){
  Farm f=new Farm(); f.setFarmerId(UUID.fromString("00000000-0000-0000-0000-000000000001")); f.setName(req.name());f.setLocation(req.location());f.setArea(req.area());f.setCrop(req.crop());return ResponseEntity.status(HttpStatus.CREATED).body(farms.save(f));
 }
 @PostMapping("/ai/chat") public Map chat(@RequestBody Map<String,String> body){return ai.post().uri("/chat").body(body).retrieve().body(Map.class);}
 @GetMapping("/market-prices") public Map market(){return Map.of("status","PROVIDER_NOT_CONFIGURED","items",List.of());}
 @GetMapping("/schemes") public List<Map<String,String>> schemes(){return List.of(Map.of("name","PM-KISAN","url","https://pmkisan.gov.in/"),Map.of("name","PM Fasal Bima Yojana","url","https://pmfby.gov.in/"));}
 @PostMapping("/consultations") public ResponseEntity<Map<String,Object>> consultation(@RequestBody ConsultationRequest r){return ResponseEntity.status(202).body(Map.of("status","DEMO_REQUEST_ACCEPTED","topic",r.topic(),"message","Demo workflow only; expert assignment requires authenticated accounts."));}
 @GetMapping("/admin/dashboard") public Map<String,Object> admin(){return Map.of("farmCount",farms.count(),"mode","MVP");}
 public record FarmRequest(@NotBlank String name,@NotBlank String location,@NotNull @DecimalMin("0.1") BigDecimal area,String crop){}
 public record ConsultationRequest(@NotBlank String topic,@NotBlank String details){}
}
