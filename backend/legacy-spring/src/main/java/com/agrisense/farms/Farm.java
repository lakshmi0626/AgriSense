package com.agrisense.farms;
import jakarta.persistence.*;
import java.math.BigDecimal;
import java.time.OffsetDateTime;
import java.util.UUID;
@Entity @Table(name="farms")
public class Farm {
 @Id @GeneratedValue(strategy=GenerationType.UUID) private UUID id;
 @Column(name="farmer_id",nullable=false) private UUID farmerId;
 @Column(nullable=false) private String name;
 @Column(nullable=false) private String location;
 @Column(name="area_acres",nullable=false) private BigDecimal area;
 @Column(name="primary_crop") private String crop;
 @Column(name="soil_type") private String soilType;
 @Column(name="created_at") private OffsetDateTime createdAt;
 @Column(name="updated_at") private OffsetDateTime updatedAt;
 @Column(name="deleted_at") private OffsetDateTime deletedAt;
 @PrePersist void create(){createdAt=OffsetDateTime.now();updatedAt=createdAt;}
 @PreUpdate void update(){updatedAt=OffsetDateTime.now();}
 public UUID getId(){return id;} public UUID getFarmerId(){return farmerId;} public void setFarmerId(UUID v){farmerId=v;}
 public String getName(){return name;} public void setName(String v){name=v;}
 public String getLocation(){return location;} public void setLocation(String v){location=v;}
 public BigDecimal getArea(){return area;} public void setArea(BigDecimal v){area=v;}
 public String getCrop(){return crop;} public void setCrop(String v){crop=v;}
}
