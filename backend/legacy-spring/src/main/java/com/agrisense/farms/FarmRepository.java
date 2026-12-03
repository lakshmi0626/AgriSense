package com.agrisense.farms;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.*;
public interface FarmRepository extends JpaRepository<Farm,UUID>{ List<Farm> findByDeletedAtIsNullOrderByCreatedAtDesc(); }
